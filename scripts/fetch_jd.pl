#!/usr/bin/perl
# Fetch full job descriptions from LinkedIn's public job page.
# Usage: perl scripts/fetch_jd.pl <outdir> <jobId> [<jobId> ...]
# Writes <outdir>/<jobId>.md for each job (title, company, criteria, posted-ago, full description).
use strict; use warnings; use utf8; use JSON::PP; use FindBin;
binmode STDOUT, ':utf8';
my ($outdir, @ids) = @ARGV;
die "usage: fetch_jd.pl <outdir> <id>...\n" unless $outdir && @ids;
mkdir $outdir;
my $cfg = decode_json(do { open my $f, '<', "$FindBin::Bin/../config/search.json" or die; local $/; <$f> });
my $sleep = $cfg->{seconds_between_requests} // 3;
my $UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';

for my $id (@ids) {
  next unless $id =~ /^\d+$/;
  my $html = '';
  for my $try (1..3) {
    sleep $sleep;
    open my $fh, '-|', 'curl', '-s', '--max-time', '30', '-A', $UA, '-H', 'Accept-Language: en-US,en;q=0.9',
      '-w', '\n__HTTP__%{http_code}', "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/$id" or die;
    local $/; $html = <$fh> // ''; close $fh;
    my ($code) = $html =~ /__HTTP__(\d+)$/; $html =~ s/\n__HTTP__\d+$//;
    last if ($code // 0) == 200;
    warn "HTTP $code for $id (try $try)\n"; $html = ''; sleep 10 * $try;
  }
  utf8::decode($html);
  unless ($html) { print "FAILED\t$id\n"; next }
  my %j;
  ($j{title})    = $html =~ /top-card-layout__title[^>]*>\s*(.*?)\s*</s;
  ($j{company})  = $html =~ /topcard__org-name-link[^>]*>\s*(.*?)\s*</s;
  ($j{location}) = $html =~ /topcard__flavor topcard__flavor--bullet[^>]*>\s*(.*?)\s*</s;
  ($j{ago})      = $html =~ /posted-time-ago__text[^>]*>\s*(.*?)\s*</s;
  ($j{applicants}) = $html =~ /num-applicants__caption[^>]*>\s*(.*?)\s*</s;
  my @crit; while ($html =~ /description__job-criteria-subheader[^>]*>\s*(.*?)\s*<.*?description__job-criteria-text[^>]*>\s*(.*?)\s*</gs) { push @crit, clean($1) . ': ' . clean($2) }
  my ($desc) = $html =~ /show-more-less-html__markup[^>]*>(.*?)<\/div>/s;
  $desc //= '';
  $desc =~ s/<br\s*\/?>/\n/g; $desc =~ s/<li[^>]*>/\n- /g; $desc =~ s/<\/(p|ul|ol|h\d)>/\n\n/g;
  $desc = clean_keep_lines($desc);
  open my $o, '>:utf8', "$outdir/$id.md" or die;
  print $o "# ", clean($j{title}), " — ", clean($j{company}), "\n\n";
  print $o "- Job ID: $id\n- URL: https://www.linkedin.com/jobs/view/$id\n";
  print $o "- Location: ", clean($j{location}), "\n- Posted: ", clean($j{ago}), "\n- Applicants: ", clean($j{applicants}), "\n";
  # Normalized count for prioritizing: "<25", "32", "200+", or "unknown"; plus an under-50 flag.
  my $a = clean($j{applicants}); my ($cnt, $under50);
  if    ($a =~ /first (\d+)/i)  { $cnt = "<$1";  $under50 = $1 <= 50 ? 'yes' : 'no' }
  elsif ($a =~ /over (\d+)/i)   { $cnt = "$1+";  $under50 = 'no' }
  elsif ($a =~ /(\d+)/)         { $cnt = $1;     $under50 = $1 < 50 ? 'yes' : 'no' }
  else                          { $cnt = 'unknown'; $under50 = 'unknown' }
  print $o "- Applicant count: $cnt\n- Under 50 applicants: $under50\n";
  print $o "- $_\n" for @crit;
  print $o "\n## Description\n\n$desc\n";
  close $o;
  print "OK\t$id\t", clean($j{title}), "\t", clean($j{company}), "\n";
}

sub clean { my $s = shift // ''; $s =~ s/<[^>]+>//g; $s = ent($s); $s =~ s/\s+/ /g; $s =~ s/^ | $//g; $s }
sub clean_keep_lines { my $s = shift; $s =~ s/<[^>]+>//g; $s = ent($s); $s =~ s/[ \t]+/ /g; $s =~ s/\n[ \t]+/\n/g; $s =~ s/\n{3,}/\n\n/g; $s =~ s/^\s+|\s+$//g; $s }
sub ent { my $s = shift; $s =~ s/&amp;/&/g; $s =~ s/&#39;|&apos;/'/g; $s =~ s/&quot;/"/g; $s =~ s/&lt;/</g; $s =~ s/&gt;/>/g; $s =~ s/&nbsp;/ /g; $s }
