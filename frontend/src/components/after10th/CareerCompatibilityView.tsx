import React from 'react';
import { ArrowRight, Banknote, Briefcase, Compass, GitBranch, Info } from 'lucide-react';
import type { FutureCareerRecommendation } from '../../lib/after10th';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader } from '../ui/Card';

interface CareerCompatibilityViewProps {
  careers: FutureCareerRecommendation[];
  riasecCode: string;
  riasecScores: Record<string, number>;
  careerEngineSource: string;
  onExploreCareerRoutes: (careerTitleOrSlug: string) => void;
}

const RIASEC_LABELS: Record<string, string> = {
  R: 'Realistic (Hands-On)',
  I: 'Investigative (Analytical)',
  A: 'Artistic (Creative)',
  S: 'Social (Helping)',
  E: 'Enterprising (Leadership)',
  C: 'Conventional (Structured)',
};

export const CareerCompatibilityView: React.FC<CareerCompatibilityViewProps> = ({
  careers,
  riasecCode,
  riasecScores,
  careerEngineSource,
  onExploreCareerRoutes,
}) => {
  return (
    <div className="space-y-6">
      {/* Stage Awareness & Salary Source Notice */}
      <div className="rounded-2xl border border-[#C5E6E4] bg-[#EAF5F4]/60 p-4 flex items-start gap-3 text-xs sm:text-sm text-[#172638]">
        <Info className="w-5 h-5 text-[#168C89] shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-bold">Future Career Directions (Separate from Post-10th Stream Ranking)</p>
          <p className="text-[#334155]">
            These careers come from our O*NET career compatibility engine based on your interests, strengths, and RIASEC profile (<strong>{riasecCode}</strong>). Click <strong>&quot;See Education Routes from 10th&quot;</strong> on any role to see which post-10th stream, diploma, or degree leads there.
          </p>
          <p className="text-xs text-[#475569]">
            <strong>Salary Note:</strong> Any India salary band shown below is an <em>indicative O*NET dataset estimate (salary_inr)</em>, not a live market survey or guaranteed starting pay. Actual pay varies widely by city, degree, employer, and experience.
          </p>
        </div>
      </div>

      {/* Compatibility Chart + RIASEC Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card padding="md" className="lg:col-span-7">
          <CardHeader
            eyebrow="Future Career Compatibility Chart"
            title="Top Long-Term Career Matches"
            subtitle={`Engine source: ${careerEngineSource === 'hybrid_vector' ? 'O*NET Hybrid Semantic Matcher' : careerEngineSource}`}
            icon={<Briefcase className="w-5 h-5 text-[#168C89]" />}
          />

          {careers.length === 0 ? (
            <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-6 text-center text-sm text-[#64748B]">
              No career compatibility matches available yet. Ensure interests and skills are filled, or verify the backend career engine is ready.
            </div>
          ) : (
            <div className="space-y-3.5" role="list" aria-label="Career compatibility scores">
              {careers.map((c) => {
                const pct = Math.min(100, Math.max(0, Math.round((c.career_compatibility_score || 0) * 100)));
                return (
                  <div key={c.slug} className="space-y-1.5">
                    <div className="flex items-center justify-between text-xs sm:text-sm gap-2">
                      <span className="font-bold text-[#172638] truncate">
                        #{c.rank} {c.title}
                      </span>
                      <span className="font-mono font-bold text-[#168C89] shrink-0">{pct}% fit</span>
                    </div>
                    <div className="h-3 bg-[#E2E8F0] rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#142B4A] to-[#168C89] transition-all duration-500"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-[#64748B]">
                      <span>{c.field}</span>
                      <span>{c.possible_routes_count} verified post-10th routes</span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </Card>

        <Card padding="md" className="lg:col-span-5">
          <CardHeader
            eyebrow="Interest Profile"
            title={`Holland RIASEC Profile (${riasecCode || '—'})`}
            subtitle="Synthesized from your 10th assessment answers."
            icon={<Compass className="w-5 h-5 text-[#168C89]" />}
          />
          <div className="space-y-3">
            {(['R', 'I', 'A', 'S', 'E', 'C'] as const).map((dim) => {
              const val = Math.round(riasecScores?.[dim] ?? 0);
              return (
                <div key={dim} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-[#172638]">{RIASEC_LABELS[dim]}</span>
                    <span className="font-mono font-bold text-[#142B4A]">{val}/100</span>
                  </div>
                  <div className="h-2 bg-[#E2E8F0] rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[#168C89] rounded-full"
                      style={{ width: `${Math.min(100, Math.max(0, val))}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>

      {/* Career Cards */}
      {careers.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {careers.map((career) => {
            const pct = Math.min(100, Math.max(0, Math.round((career.career_compatibility_score || 0) * 100)));
            const entrySalary = career.salary_india?.fresher || career.salary_india?.entry;
            const reasons = Array.isArray(career.why_it_matches)
              ? career.why_it_matches
              : typeof career.why_it_matches === 'string' && career.why_it_matches.trim()
                ? [career.why_it_matches]
                : [];
            const skills = Array.isArray(career.required_skills) ? career.required_skills : [];
            return (
              <Card key={career.slug} hoverable padding="md" className="flex flex-col justify-between gap-4">
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <Badge variant="brand" size="xs">{career.field}</Badge>
                    <Badge variant="navy" size="xs">{pct}% Compatibility</Badge>
                  </div>
                  <h4 className="text-lg font-extrabold text-[#172638]">{career.title}</h4>
                  <p className="text-xs text-[#64748B] italic">{career.stage_note}</p>

                  {reasons.length > 0 && (
                    <ul className="text-xs text-[#334155] space-y-1">
                      {reasons.slice(0, 2).map((reason) => (
                        <li key={reason} className="flex items-start gap-1.5">
                          <span className="text-[#168C89] font-bold">•</span>
                          <span>{reason}</span>
                        </li>
                      ))}
                    </ul>
                  )}

                  {skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {skills.slice(0, 4).map((sk) => (
                        <span
                          key={sk}
                          className="px-2 py-0.5 rounded-md bg-[#F1F5F9] text-[#334155] text-[11px] font-medium border border-[#E2E8F0]"
                        >
                          {sk}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="pt-3 border-t border-[#E2E8F0] flex items-center justify-between gap-2 flex-wrap">
                  {entrySalary ? (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#475569]" title="Indicative O*NET dataset estimate — not verified against live pay surveys">
                      <Banknote className="w-3.5 h-3.5 text-[#168C89]" />
                      Est. Entry (Indicative*): {entrySalary}
                    </span>
                  ) : (
                    <span className="text-xs text-[#64748B]">{career.possible_routes_count} post-10th paths</span>
                  )}

                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    leftIcon={<GitBranch className="w-3.5 h-3.5" />}
                    rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                    onClick={() => onExploreCareerRoutes(career.slug || career.title)}
                  >
                    See Education Routes from 10th
                  </Button>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default CareerCompatibilityView;
