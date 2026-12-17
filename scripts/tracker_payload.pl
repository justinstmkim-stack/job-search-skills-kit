#!/usr/bin/perl
# Build the tracker "suggestions" document for one job folder.
# Usage: perl scripts/tracker_payload.pl <job folder>
# Reads  <folder>/tracker_meta.json  (job info the agent writes: company, role, grade, score, applicants, location,
#                                     posted, job_url, why, gaps, scan_date, rank, status, jd_brief, jd_parse, ...)
#        <folder>/resume.json        (lines + red notes)
#        profile/base_resume.json    (header: name and contact line)
# Writes <folder>/tracker_suggestion.json  -> write it to the tracker as suggestions/<job id>.
use strict; use warnings; use JSON::PP; use Cwd qw(abs_path); use FindBin;
my $dir = shift or die "usage: tracker_payload.pl <job folder>\n";
$dir = abs_path($dir);
my $J = JSON::PP->new->utf8->canonical->pretty;
sub rd { my $f = shift; open my $h, '<:raw', $f or die "$f: $!"; local $/; $J->decode(<$h>) }
my $meta = -e "$dir/tracker_meta.json" ? rd("$dir/tracker_meta.json") : {};
my $r = rd("$dir/resume.json");
my $base = rd("$FindBin::Bin/../profile/base_resume.json");

my %doc = %$meta;
$doc{header} = { %{ $base->{header} || {} }, education => $r->{education} || $base->{education} };
$doc{resume} = {
  headline       => $r->{headline} // "",
  font           => $r->{font} // ($base->{font} // ""),
  annotation_key => $r->{annotation_key} || [],
  summary        => $r->{summary} || [],
  summary_notes  => $r->{summary_notes} || [],
  experience     => [ map { { company => $_->{company}, dates => $_->{dates}, title => $_->{title},
                              location => $_->{location}, bullets => $_->{bullets} || [], notes => $_->{notes} || [] } }
                      @{ $r->{experience} || [] } ],
  skills         => $r->{skills} || [],
  skills_notes   => $r->{skills_notes} || [],
};
my ($draft) = glob("'$dir'/Resume_*_DRAFT.docx");
$doc{draft_docx_path} = $draft if $draft;
$doc{status} //= 'review';
$doc{job_folder} = $dir;
if (-e "$dir/jd.md") {
  open my $jf, "<:raw", "$dir/jd.md"; local $/; my $jd = <$jf>; utf8::decode($jd);
  my ($desc) = $jd =~ /## Description\s*\n(.*)/s;
  $doc{jd_text} = ($desc // $jd) =~ s/\n{3,}/\n\n/gr;
}
open my $o, '>:raw', "$dir/tracker_suggestion.json" or die $!;
print $o $J->encode(\%doc);
close $o;
print "$dir/tracker_suggestion.json\n";
