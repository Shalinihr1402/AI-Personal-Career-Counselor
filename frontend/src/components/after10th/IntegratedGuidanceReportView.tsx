import React from 'react';
import {
  CheckCircle2,
  ClipboardCheck,
  Compass,
  FileText,
  GraduationCap,
  Printer,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import {
  formatEligibilityLabel,
  formatVerificationLabel,
  type IntegratedGuidanceReport,
} from '../../lib/after10th';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader } from '../ui/Card';

interface IntegratedGuidanceReportViewProps {
  report: IntegratedGuidanceReport;
  onExploreCareerRoutes: (careerSlugOrTitle: string) => void;
}

export const IntegratedGuidanceReportView: React.FC<IntegratedGuidanceReportViewProps> = ({
  report,
  onExploreCareerRoutes,
}) => {
  const secA = report.section_a_student_profile_summary;
  const secB = report.section_b_ranked_educational_pathways;
  const secF = report.section_f_future_education_options;
  const secG = report.section_g_future_career_recommendations;
  const secH = report.section_h_education_required_for_careers;
  const secI = report.section_i_alternative_routes;
  const secJ = report.section_j_suggested_next_steps;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white rounded-2xl border border-[#E2E8F0] p-4">
        <div>
          <Badge variant="brand" size="xs">Complete A–J Report • v{report.report_version}</Badge>
          <h3 className="text-lg font-extrabold text-[#172638] mt-1">
            Personalized Guidance Report
          </h3>
          <p className="text-xs text-[#64748B]">
            Combines your profile (Section A), Education Path Suitability &amp; Eligibility (Sections B–F), O*NET Careers (Sections G–I), and Next Steps (Section J).
          </p>
        </div>
        <Button
          type="button"
          variant="outline"
          size="sm"
          leftIcon={<Printer className="w-4 h-4" />}
          onClick={() => window.print()}
          className="print:hidden"
        >
          Print / Save PDF
        </Button>
      </div>

      {/* Section A: Student Profile Summary */}
      <Card padding="md">
        <CardHeader
          eyebrow="Section A"
          title="Student Profile & Evidence Summary"
          icon={<FileText className="w-5 h-5 text-[#168C89]" />}
          badge={
            <Badge variant={report.is_provisional ? 'warning' : 'success'} size="xs">
              {Math.round((secA.completeness_ratio || 0) * 100)}% Complete · RIASEC {secA.riasec_code}
            </Badge>
          }
        />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs sm:text-sm">
          <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3.5 space-y-1">
            <span className="font-bold text-[#172638] block">Academic Context</span>
            <p className="text-[#475569]">State: {secA.state_code} · {secA.board}</p>
            <p className="text-[#475569]">Medium: {secA.medium_of_instruction}</p>
            <p className="text-[#475569]">
              Aggregate Marks: {secA.aggregate_percentage !== null ? `${secA.aggregate_percentage}%` : 'Not provided'}
            </p>
          </div>
          <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3.5 space-y-1">
            <span className="font-bold text-[#172638] block">Favourite Subjects &amp; Learning</span>
            <p className="text-[#475569]">Enjoyed: {secA.favourite_subjects.join(', ') || 'None specified'}</p>
            <p className="text-[#475569]">Learning Style: {secA.learning_preferences.join(', ') || 'Not specified'}</p>
            <p className="text-[#475569]">Strengths: {secA.skills_and_strengths?.strength_tags?.join(', ') || 'Rated via comfort scale'}</p>
          </div>
          <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3.5 space-y-1">
            <span className="font-bold text-[#172638] block">Career Exploration Mode</span>
            <p className="text-[#475569]">
              {secA.unsure_about_career
                ? 'Explicitly exploring options ("Not sure yet")'
                : secA.curious_careers.join(', ') || 'No specific target chosen yet'}
            </p>
            <p className="text-[#475569]">Top Interests: {secA.interests?.topics_to_explore?.slice(0, 4).join(', ') || 'General'}</p>
          </div>
        </div>
      </Card>

      {/* Sections B–E Matrix Table */}
      <Card padding="md" className="overflow-x-auto">
        <CardHeader
          eyebrow="Sections B, C, D & E"
          title="Ranked Pathways: Suitability vs. Readiness vs. Admission Eligibility"
          subtitle="All three dimensions are scored separately and never mixed."
          icon={<ShieldCheck className="w-5 h-5 text-[#168C89]" />}
        />
        <table className="w-full text-left text-xs border-collapse min-w-[680px]">
          <thead>
            <tr className="border-b border-[#E2E8F0] text-[#64748B] uppercase tracking-wider">
              <th className="py-2.5 pr-3">Rank &amp; Pathway</th>
              <th className="py-2.5 px-3">Section C: Suitability</th>
              <th className="py-2.5 px-3">Section D: Marks Readiness</th>
              <th className="py-2.5 px-3">Section E: Admission Eligibility</th>
              <th className="py-2.5 pl-3">Verification</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#F1F5F9]">
            {secB.map((item, idx) => {
              const elig = formatEligibilityLabel(item.formal_eligibility.formal_eligibility_status);
              const ver = formatVerificationLabel(item.verification_status);
              return (
                <tr key={item.pathway_id}>
                  <td className="py-3 pr-3 font-bold text-[#172638]">
                    #{idx + 1} {item.pathway_name}
                    <span className="block text-[11px] font-normal text-[#64748B]">{item.duration}</span>
                  </td>
                  <td className="py-3 px-3 font-bold text-[#168C89]">
                    {item.suitability_score}%
                    <span className="block text-[11px] font-normal text-[#64748B]">{item.match_category}</span>
                  </td>
                  <td className="py-3 px-3 text-[#334155]">
                    {item.academic_readiness.score !== null ? `${item.academic_readiness.score}%` : 'Unassessed'}
                    <span className="block text-[11px] text-[#64748B]">{item.academic_readiness.band}</span>
                  </td>
                  <td className="py-3 px-3">
                    <Badge variant={elig.variant} size="xs">{elig.label}</Badge>
                  </td>
                  <td className="py-3 pl-3">
                    <Badge variant={ver.variant} size="xs">{ver.label}</Badge>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>

      {/* Section F: Future Education Options */}
      {secF.length > 0 && (
        <Card padding="md">
          <CardHeader
            eyebrow="Section F"
            title="Degrees & Professional Qualifications Unlocked"
            icon={<GraduationCap className="w-5 h-5 text-[#168C89]" />}
          />
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {secF.slice(0, 9).map((deg) => (
              <div key={`${deg.via_pathway_id}-${deg.id}`} className="rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] p-3.5 text-xs">
                <p className="font-bold text-[#172638]">{deg.program_name || deg.qualification_name}</p>
                <p className="text-[#168C89] font-semibold mt-1">Via {deg.via_pathway_name}</p>
                {deg.typical_entrances && deg.typical_entrances.length > 0 && (
                  <p className="text-[#64748B] mt-1">Entrance: {deg.typical_entrances.join(', ')}</p>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Sections G & H: Future Careers & Education Required */}
      <Card padding="md">
        <CardHeader
          eyebrow="Sections G & H"
          title="Matched Future Careers & Required Education Routes"
          icon={<Compass className="w-5 h-5 text-[#168C89]" />}
        />
        {secG.length === 0 ? (
          <p className="text-sm text-[#64748B]">No future career matches generated for this assessment.</p>
        ) : (
          <div className="space-y-3">
            {secH.map((entry) => {
              const matchedCareer = secG.find((c) => c.slug === entry.career_slug);
              return (
                <div key={entry.career_slug} className="rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-sm font-extrabold text-[#172638]">{entry.career_title}</span>
                      {matchedCareer && (
                        <Badge variant="brand" size="xs">
                          {Math.round(matchedCareer.career_compatibility_score * 100)}% Career Fit
                        </Badge>
                      )}
                      {entry.is_mandatory_statutory && (
                        <Badge variant="warning" size="xs">Statutory Stream Rule</Badge>
                      )}
                    </div>
                    <p className="text-xs text-[#475569]">
                      {entry.routes_from_10th.length > 0
                        ? `Routes from 10th: ${entry.routes_from_10th.map((r) => r.starting_pathway_name).join(' · ')}`
                        : entry.onet_typical_education || 'Check verified qualification requirements.'}
                    </p>
                  </div>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => onExploreCareerRoutes(entry.career_slug || entry.career_title)}
                  >
                    Trace Routes
                  </Button>
                </div>
              );
            })}
          </div>
        )}
      </Card>

      {/* Section I & Section J */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card padding="md">
          <CardHeader
            eyebrow="Section I"
            title="Alternative Streams & Options"
            icon={<Sparkles className="w-5 h-5 text-[#168C89]" />}
          />
          <div className="space-y-2.5 text-xs">
            {secI.alternative_streams.slice(0, 4).map((alt) => (
              <div key={alt.pathway_id} className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#172638]">{alt.pathway_name}</span>
                  <span className="font-bold text-[#168C89]">{alt.suitability_score}%</span>
                </div>
                <p className="text-[#475569] mt-1">{alt.why_it_matches}</p>
              </div>
            ))}
          </div>
        </Card>

        <Card padding="md" className="border-[#C5E6E4] bg-[#F8FCFB]">
          <CardHeader
            eyebrow="Section J"
            title="Suggested Next Steps & Admission Checklist"
            icon={<ClipboardCheck className="w-5 h-5 text-[#168C89]" />}
          />
          <div className="space-y-3 text-xs sm:text-sm text-[#334155]">
            <p className="font-bold text-[#142B4A] bg-white rounded-xl border border-[#C5E6E4] p-3">
              {secJ.recommended_next_education_step}
            </p>
            {secJ.subjects_to_focus_on.length > 0 && (
              <div>
                <span className="font-bold text-[#172638] block mb-1">Subjects to Focus On:</span>
                <p>{secJ.subjects_to_focus_on.join(' · ')}</p>
              </div>
            )}
            {secJ.skills_to_develop.length > 0 && (
              <div>
                <span className="font-bold text-[#172638] block mb-1">Skills &amp; Preparation:</span>
                <p>{secJ.skills_to_develop.join(' · ')}</p>
              </div>
            )}
            {secJ.admission_requirements_to_verify.length > 0 && (
              <div>
                <span className="font-bold text-[#172638] block mb-1">Verify Before Admission:</span>
                <ul className="space-y-1 text-xs">
                  {secJ.admission_requirements_to_verify.map((v) => (
                    <li key={v} className="flex items-start gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5 text-[#168C89] shrink-0 mt-0.5" />
                      <span>{v}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default IntegratedGuidanceReportView;
