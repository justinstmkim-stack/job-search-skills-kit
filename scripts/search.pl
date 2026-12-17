#!/usr/bin/perl
# Scan LinkedIn's public (logged-out) job search for new postings.
# Usage: perl scripts/search.pl [--all] [--only "kw1,kw2"]
#   --all  = don't skip previously seen jobs
#   --only = search just the keyword groups containing these terms this run, e.g. --only "audience research"
# Output: data/runs/<stamp>/candidates.tsv  (prints the path on the last line)
use strict; use warnings; use utf8;
use JSON::PP; use POSIX qw(strftime); use FindBin;
binmode STDOUT, ':utf8';

my $ROOT = "$FindBin::Bin/..";
my $show_all = grep { $_ eq '--all' } @ARGV;
my $cfg = decode_json(slurp("$ROOT/config/search.json"));
my ($only) = map { $ARGV[$_+1] } grep { $ARGV[$_] eq '--only' } 0..$#ARGV;
if (defined $only) {
  my %want = map { lc($_) => 1 } split /\s*,\s*/, $only;
  $cfg->{keywords} = [ grep { my $k = lc $_; grep { index($k, $_) >= 0 } keys %want } @{$cfg->{keywords}} ];
  die "--only matched no configured keywords\n" unless @{$cfg->{keywords}};
}
my $now = time;
my $stamp = strftime("%Y-%m-%d_%H%M", localtime $now);
my $rundir = "$ROOT/data/runs/$stamp";

my $UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';
my $secs = $cfg->{posted_within_hours} * 3600;
my $sleep = $cfg->{seconds_between_requests} // 5;

# Only one search at a time (overlapping searches double the traffic to LinkedIn).
mkdir "$ROOT/data";
my $PIDFILE = "$ROOT/data/.search.pid";
if (open my $pf, '<', $PIDFILE) {
  my $other = <$pf> // ''; chomp $other;
  die "Another search is already running (pid $other). Not starting a second one.\n"
    if $other =~ /^\d+$/ && $other != $$ && kill(0, $other);
}
{ open my $pf, '>', $PIDFILE or die; print $pf "$$\n" }
mkdir "$ROOT/data/runs"; mkdir $rundir;
END {
  if ($PIDFILE && open my $pf, '<', $PIDFILE) {
    my $p = <$pf> // ''; close $pf; chomp $p;
    unlink $PIDFILE if $p eq "$$";   # only remove our own lock
  }
}

# Stop early when LinkedIn rate-limits (HTTP 429) instead of retrying for hours; keep what was found.
my $max_consec = $cfg->{max_consecutive_429} // 5;
my $max_total  = $cfg->{max_total_429} // 20;
my $deadline   = $now + 60 * ($cfg->{max_search_minutes} // 45);
my ($n429, $consec429, $stopped) = (0, 0, '');

my %seen = load_ids("$ROOT/data/seen_jobs.tsv");
my (%jobs, @order);

# Keyword-first, so if a run stops early the top keywords (config order) have covered every location.
for my $kw (@{$cfg->{keywords}}) {
  for my $loc (@{$cfg->{locations}}) {
    last if $stopped;
    my %q = (keywords => $kw, location => $loc->{query}, f_TPR => "r$secs");
    $q{f_WT} = 2 if $loc->{workplace} eq 'remote';
    $q{distance} = $cfg->{radius_miles} if $loc->{workplace} ne 'remote';
    my $start = 0;
    for my $page (0..($cfg->{max_pages_per_search} // 4) - 1) {
      last if $stopped;
      my $url = $page == 0
        ? "https://www.linkedin.com/jobs/search?" . qs(%q)
        : "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?" . qs(%q, start => $start);
      my $html = fetch($url);
      my @cards = parse_cards($html);
      last unless @cards;
      $start += scalar @cards;
      my $new = 0;
      for my $c (@cards) {
        $c->{search} = "$loc->{label}";
        $c->{workplace_hint} = $loc->{workplace} eq 'remote' ? 'Remote' : '';
        if (!$jobs{$c->{id}}) { $jobs{$c->{id}} = $c; push @order, $c->{id}; $new++ }
        elsif ($c->{workplace_hint} eq 'Remote') { $jobs{$c->{id}}{workplace_hint} = 'Remote' }
      }
      last if $new == 0 || @cards < 10;
    }
  }
}

# ---- Real postings only: flag reposts by job-ID age ----
# LinkedIn job IDs rise steadily (~ids_per_day). A repost keeps its old ID but gets a fresh "posted" date,
# so if the ID was created repost_gap_days+ before the listed date, it's a repost.
my $rate = $cfg->{ids_per_day} || 450000;
my $gap_max = $cfg->{repost_gap_days} // 7;
my ($ref_id) = sort { $b <=> $a } @order;          # newest ID seen this run ≈ "now"
for my $id (@order) {
  my $c = $jobs{$id};
  my $posted_days = age_days($c->{ago}, $c->{date});
  my $id_days = ($ref_id - $id) / $rate;
  $c->{repost_gap} = defined $posted_days ? sprintf('%.1f', $id_days - $posted_days) : '';
  $c->{is_repost} = (defined $posted_days && $id_days - $posted_days > $gap_max) ? 1 : 0;
}


# Title filters + dedupe.
my @must = map { lc } @{$cfg->{title_must_match_any}};
my @excl = map { lc } @{$cfg->{title_exclude_any}};
my %requires = map { lc($_) => [ map { lc } @{$cfg->{title_requires}{$_}} ] } keys %{$cfg->{title_requires} || {}};
# A title passes if it contains a must-match term; terms listed in title_requires also need one of their words.
sub title_ok {
  my $t = shift;
  for my $m (@must) {
    next if index($t, $m) < 0;
    my $req = $requires{$m} or return 1;
    return 1 if grep { $t =~ /\b\Q$_\E/ } @$req;
  }
  return 0;
}
my %unless = map { lc($_) => [ map { lc } @{$cfg->{title_exclude_unless}{$_}} ] } keys %{$cfg->{title_exclude_unless} || {}};
# A title with a title_exclude_unless key is dropped unless it also has one of that key's words.
sub excluded_unless { my $t = shift; for my $k (keys %unless) { next unless $t =~ /\b\Q$k\E/; return 1 unless grep { $t =~ /\b\Q$_\E/ } @{$unless{$k}} } return 0 }
my @relist = map { lc } @{$cfg->{relisting_companies_exclude} || []};
my %seen_role = load_roles("$ROOT/data/seen_jobs.tsv");   # same title+company seen in an earlier run
my ($dropped_title, $dropped_seen, $dropped_dup, $dropped_repost, $dropped_relist, $dropped_samerole) = (0,0,0,0,0,0);
my (%dup, @rows);
open my $rp, '>:utf8', "$rundir/dropped_not_real.tsv" or die;
print $rp join("\t", qw(id reason title company posted repost_gap_days url)), "\n";
for my $id (@order) {
  my $c = $jobs{$id}; my $t = lc $c->{title};
  if (!title_ok($t) or grep { $t =~ /\b\Q$_\E\b/ } @excl or excluded_unless($t)) { $dropped_title++; next }
  if ($seen{$id} && !$show_all) { $dropped_seen++; next }
  my $why = $c->{is_repost} ? 'repost (old job ID, fresh date)'
          : (grep { index(lc($c->{company}), $_) == 0 } @relist) ? 'job-board relist of another company'
          : (!$show_all && $seen_role{role_key($c->{title}, $c->{company})}) ? 'same role already seen under another ID'
          : '';
  if ($why) {
    print $rp join("\t", $id, $why, $c->{title}, $c->{company}, $c->{ago} // '', $c->{repost_gap}, "https://www.linkedin.com/jobs/view/$id"), "\n";
    $why =~ /^repost/ ? $dropped_repost++ : $why =~ /^job-board/ ? $dropped_relist++ : $dropped_samerole++;
    next;
  }
  # Same role posted in several cities -> keep one row, list the other locations on it.
  my $key = lc("$c->{title}|$c->{company}");
  if (my $first = $dup{$key}) {
    $first->{location} .= " / $c->{location}";
    $first->{workplace_hint} = 'Remote' if $c->{workplace_hint} eq 'Remote';
    $dropped_dup++; next;
  }
  $dup{$key} = $c; push @rows, $c;
}
open my $out, '>:utf8', "$rundir/candidates.tsv" or die;
print $out join("\t", qw(id title company location posted ago workplace_hint found_via url)), "\n";
for my $c (@rows) {
  print $out join("\t", map { $_ // '' } @$c{qw(id title company location date ago workplace_hint search)},
    "https://www.linkedin.com/jobs/view/$c->{id}"), "\n";
}
close $out; close $rp;
printf "Scanned %d unique postings. Kept %d new real candidates (%d filtered by title, %d already seen, %d multi-city duplicates,\n" .
  "  NOT REAL: %d reposts, %d job-board relists, %d same role under a new ID -> see dropped_not_real.tsv).\n",
  scalar @order, scalar @rows, $dropped_title, $dropped_seen, $dropped_dup, $dropped_repost, $dropped_relist, $dropped_samerole;
if ($stopped) {
  # Partial run: say so; the next scan's time window catches up.
  print "PARTIAL: stopped searching early: $stopped. Kept what was found; the next scan covers the rest.\n";
}
print "$rundir/candidates.tsv\n";

# ---------- helpers ----------
sub fetch {
  my ($url) = @_;
  for my $try (1..3) {
    return '' if $stopped;
    if (time > $deadline) { $stopped = "time limit (" . ($cfg->{max_search_minutes} // 45) . " min)"; return '' }
    sleep $sleep + int(rand(4));   # a little jitter so requests aren't machine-regular
    open my $fh, '-|', 'curl', '-s', '-L', '--max-time', '30', '-A', $UA,
      '-H', 'Accept-Language: en-US,en;q=0.9', '-H', 'Accept: text/html',
      '-w', '\n__HTTP__%{http_code}', $url or die;
    local $/; my $body = <$fh>; close $fh;
    $body //= '';
    my ($code) = $body =~ /__HTTP__(\d+)$/; $code //= 0;
    $body =~ s/\n__HTTP__\d+$//;
    utf8::decode($body);
    if ($code == 200) { $consec429 = 0; return $body }
    warn "HTTP $code (try $try) $url\n";
    return '' if $code == 400 || $code == 404;
    if ($code == 429) {
      $n429++; $consec429++;
      if ($consec429 >= $max_consec || $n429 >= $max_total) {
        $stopped = "LinkedIn rate limit ($n429 HTTP 429 replies, $consec429 in a row)"; return '';
      }
    }
    sleep 30 * $try;   # back off on 429 / errors
  }
  return '';
}
sub parse_cards {
  my ($html) = @_; my @out;
  my @chunks = split /(?=<div[^>]*data-entity-urn="urn:li:jobPosting:)|(?=<a[^>]*data-entity-urn="urn:li:jobPosting:)/, $html;
  for my $ch (@chunks) {
    my ($id) = $ch =~ /urn:li:jobPosting:(\d+)/ or next;
    my %c = (id => $id);
    ($c{title})    = $ch =~ /base-search-card__title[^>]*>\s*(.*?)\s*</s;
    ($c{company})  = $ch =~ /base-search-card__subtitle[^>]*>\s*(?:<a[^>]*>)?\s*(.*?)\s*</s;
    ($c{location}) = $ch =~ /job-search-card__location[^>]*>\s*(.*?)\s*</s;
    ($c{date}, $c{ago}) = $ch =~ /<time[^>]*datetime="([^"]+)"[^>]*>\s*(.*?)\s*<\/time>/s;
    next unless $c{title};
    $c{$_} = clean($c{$_}) for qw(title company location ago);
    push @out, \%c;
  }
  return @out;
}
sub clean { my $s = shift // ''; $s =~ s/<[^>]+>//g; $s =~ s/&amp;/&/g; $s =~ s/&#39;|&apos;/'/g; $s =~ s/&quot;/"/g; $s =~ s/\s+/ /g; $s =~ s/^ | $//g; $s }
sub qs { my %h = @_; join '&', map { "$_=" . uri($h{$_}) } sort keys %h }
sub uri { my $s = shift; utf8::encode($s); $s =~ s/([^A-Za-z0-9\-_.~])/sprintf("%%%02X", ord $1)/ge; $s }
sub slurp { open my $f, '<', shift or die $!; local $/; <$f> }
sub load_ids { my %h; open my $f, '<', shift or return %h; while (<$f>) { $h{$1} = 1 if /^(\d+)\t/ } %h }
# seen_jobs.tsv columns: id date_seen status fit company title url
sub load_roles { my %h; open my $f, '<:utf8', shift or return %h; <$f>; while (<$f>) { chomp; my @c = split /\t/; $h{role_key($c[5], $c[4])} = 1 if @c > 5 } %h }
# Same-role key: lowercased title|company, ignoring bracketed req codes like "[AQ-29049]" (Aquent re-codes relists).
sub role_key { my ($t, $co) = @_; $t //= q(); $t =~ s/\s*[\[(][A-Z]{1,5}-?\d{3,}[\])]//g; $t =~ s/\s+/ /g; $t =~ s/^ | $//g; lc("$t|" . ($co // q())) }
# Days since the listed date, from "3 hours ago" / "2 days ago" / "1 week ago", else from the YYYY-MM-DD date.
sub age_days {
  my ($ago, $date) = @_;
  if (($ago // '') =~ /(\d+)\s+(minute|hour|day|week|month)/) {
    return $1 * { minute => 1/1440, hour => 1/24, day => 1, week => 7, month => 30 }->{$2};
  }
  if (($date // '') =~ /^(\d{4})-(\d\d)-(\d\d)$/) { return (time - POSIX::mktime(0,0,12,$3,$2-1,$1-1900)) / 86400 }
  return undef;
}
