import React, { useState } from 'react';
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Clock,
  ExternalLink,
  GitCompare,
  GraduationCap,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import {
  CATEGORY_LABELS,
  formatEligibilityLabel,
  formatVerificationLabel,
  type StreamRecommendation,
} from '../../lib/after10th';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader } from '../ui/Card';

interface PathwayDashboardProps {
  recommendations: StreamRecommendation[];
  onInspectPathway: (pathwayId: string) => void;
}

export const PathwayDashboard: React.FC<PathwayDashboardProps> = ({
  recommendations,
  onInspectPathway,
}) => {
  const [compareIds, setCompareIds] = useState<string[]>(
    recommendations.slice(0, 2).map((r) => r.pathway_id),
  );
  const [showCompareTable, setShowCompareTable] = useState(false);

  const toggleCompare = (id: string) => {
    setCompareIds((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id);
      if (prev.length >= 3) return [...prev.slice(1), id];
      return [...prev, id];
    });
  };

  const comparedPathways = recommendations.filter((r) => compareIds.includes(r.pathway_id));

  if (recommendations.length === 0) {
    return (
      <Card padding="lg" className="text-center">
        <AlertCircle className="w-10 h-10 text-amber-500 mx-auto mb-3" />
        <h3 className="text-lg font-extrabold text-[#172638]">No Stream Matches Found Yet</h3>
        <p className="text-sm text-[#64748B] max-w-md mx-auto mt-1">
          Complete your interests, favourite subjects, and skills in the assessment so we can evaluate all Karnataka post-10th pathways for you.
        </p>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Compare Toolbar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white rounded-2xl border border-[#E2E8F0] p-4">
        <div>
          <h3 className="text-sm sm:text-base font-extrabold text-[#172638]">
            Recommended Education Paths ({recommendations.length} options)
          </h3>
          <p className="text-xs text-[#64748B]">
            Select up to 3 pathways using &quot;Compare&quot; to inspect subjects, eligibility, and future degrees side by side.
          </p>
        </div>
        <Button
          type="button"
          variant={showCompareTable ? 'primary' : 'secondary'}
          size="sm"
          leftIcon={<GitCompare className="w-4 h-4" />}
          disabled={comparedPathways.length < 2}
          onClick={() => setShowCompareTable((v) => !v)}
        >
          {showCompareTable ? 'Hide Comparison Table' : `Compare Selected (${comparedPathways.length})`}
        </Button>
      </div>

      {/* Side-by-Side Comparison Matrix */}
      {showCompareTable && comparedPathways.length >= 2 && (
        <Card padding="md" className="overflow-x-auto border-[#C5E6E4]">
          <CardHeader
            eyebrow="Side-by-Side Matrix"
            title="Compare Post-10th Pathways"
            subtitle="Suitability, readiness, formal rules, and next qualifications compared transparently."
          />
          <table className="w-full text-left text-xs border-collapse min-w-[640px]">
            <thead>
              <tr className="border-b border-[#E2E8F0] text-[#64748B] uppercase tracking-wider">
                <th className="py-2.5 pr-4 font-bold w-40">Criterion</th>
                {comparedPathways.map((p) => (
                  <th key={p.pathway_id} className="py-2.5 px-3 font-extrabold text-[#172638] text-sm">
                    {p.pathway_name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F1F5F9]">
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Personal Suitability</td>
                {comparedPathways.map((p) => (
                  <td key={p.pathway_id} className="py-3 px-3 font-bold text-[#168C89]">
                    {p.suitability_score}% ({p.match_category})
                  </td>
                ))}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Academic Readiness</td>
                {comparedPathways.map((p) => (
                  <td key={p.pathway_id} className="py-3 px-3">
                    {p.academic_readiness.score !== null ? `${p.academic_readiness.score}% — ` : ''}
                    {p.academic_readiness.band}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Admission Eligibility</td>
                {comparedPathways.map((p) => {
                  const elig = formatEligibilityLabel(p.formal_eligibility.formal_eligibility_status);
                  return (
                    <td key={p.pathway_id} className="py-3 px-3">
                      <Badge variant={elig.variant} size="xs">{elig.label}</Badge>
                    </td>
                  );
                })}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Duration</td>
                {comparedPathways.map((p) => (
                  <td key={p.pathway_id} className="py-3 px-3 text-[#475569]">{p.duration}</td>
                ))}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Core Subjects</td>
                {comparedPathways.map((p) => (
                  <td key={p.pathway_id} className="py-3 px-3 text-[#475569]">
                    {p.subjects_to_study.slice(0, 4).join(', ')}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Next Education</td>
                {comparedPathways.map((p) => (
                  <td key={p.pathway_id} className="py-3 px-3 text-[#475569]">
                    {p.future_education_options
                      .slice(0, 3)
                      .map((o) => o.program_name || o.qualification_name)
                      .join(' · ')}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="py-3 pr-4 font-bold text-[#334155]">Verification</td>
                {comparedPathways.map((p) => {
                  const ver = formatVerificationLabel(p.verification_status);
                  return (
                    <td key={p.pathway_id} className="py-3 px-3">
                      <Badge variant={ver.variant} size="xs">{ver.label}</Badge>
                    </td>
                  );
                })}
              </tr>
            </tbody>
          </table>
        </Card>
      )}

      {/* Individual Recommendation Cards */}
      <div className="grid grid-cols-1 gap-5">
        {recommendations.map((rec, index) => {
          const eligBadge = formatEligibilityLabel(rec.formal_eligibility.formal_eligibility_status);
          const verBadge = formatVerificationLabel(rec.verification_status);
          const isCompared = compareIds.includes(rec.pathway_id);

          return (
            <Card key={rec.pathway_id} hoverable padding="md" className={index === 0 ? 'border-[#168C89]/60 ring-1 ring-[#168C89]/20' : ''}>
              {/* Card Header */}
              <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4 pb-4 border-b border-[#E2E8F0]">
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2 flex-wrap">
                    <Badge variant={index === 0 ? 'navy' : 'default'} size="xs">
                      Option #{index + 1} · {rec.code}
                    </Badge>
                    <Badge variant="neutral" size="xs">
                      {CATEGORY_LABELS[rec.category] || rec.category}
                    </Badge>
                    <Badge variant={verBadge.variant} size="xs" icon={rec.verification_status === 'verified_official' ? <ShieldCheck className="w-3 h-3" /> : <ShieldAlert className="w-3 h-3" />}>
                      {verBadge.label}
                    </Badge>
                  </div>
                  <h4 className="text-lg sm:text-xl font-extrabold text-[#172638]">
                    {rec.pathway_name}
                  </h4>
                  <p className="text-xs sm:text-sm text-[#475569] leading-relaxed">
                    <Sparkles className="w-3.5 h-3.5 inline text-[#168C89] mr-1.5 -mt-0.5" />
                    {rec.why_it_matches}
                  </p>
                </div>

                {/* 3 Separated Pillars Pills */}
                <div className="grid grid-cols-3 sm:flex sm:flex-wrap lg:flex-nowrap items-stretch gap-2.5 shrink-0">
                  <div className="rounded-xl bg-[#EAF5F4] border border-[#C5E6E4] px-3.5 py-2 text-center min-w-[105px]">
                    <span className="text-[10px] font-bold uppercase text-[#116A68] block">Personal Fit</span>
                    <span className="text-lg font-extrabold text-[#142B4A]">{rec.suitability_score}%</span>
                    <span className="text-[10px] text-[#168C89] font-semibold block">{rec.match_category}</span>
                  </div>

                  <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] px-3.5 py-2 text-center min-w-[105px]">
                    <span className="text-[10px] font-bold uppercase text-[#64748B] block">Marks Readiness</span>
                    <span className="text-lg font-extrabold text-[#172638]">
                      {rec.academic_readiness.score !== null ? `${rec.academic_readiness.score}%` : '—'}
                    </span>
                    <span className="text-[10px] text-[#475569] font-medium block truncate max-w-[110px]">
                      {rec.academic_readiness.band.split(' ')[0]}
                    </span>
                  </div>

                  <div className="rounded-xl bg-white border border-[#E2E8F0] px-3.5 py-2 flex flex-col items-center justify-center min-w-[125px]">
                    <span className="text-[10px] font-bold uppercase text-[#64748B] block mb-1">Admission Status</span>
                    <Badge variant={eligBadge.variant} size="xs">{eligBadge.label}</Badge>
                  </div>
                </div>
              </div>

              {/* Card Body Details */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 py-4 text-xs sm:text-sm">
                <div>
                  <span className="text-xs font-bold uppercase tracking-wider text-[#64748B] flex items-center gap-1.5 mb-2">
                    <BookOpen className="w-3.5 h-3.5 text-[#168C89]" />
                    Subjects You Study ({rec.duration})
                  </span>
                  <ul className="space-y-1 text-xs text-[#334155]">
                    {rec.subjects_to_study.slice(0, 5).map((s) => (
                      <li key={s} className="flex items-start gap-1.5">
                        <span className="text-[#168C89] font-bold">•</span>
                        <span>{s}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div>
                  <span className="text-xs font-bold uppercase tracking-wider text-[#64748B] flex items-center gap-1.5 mb-2">
                    <GraduationCap className="w-3.5 h-3.5 text-[#168C89]" />
                    Degrees &amp; Next Qualifications
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {rec.future_education_options.slice(0, 4).map((opt) => (
                      <span
                        key={opt.id}
                        className="px-2.5 py-1 rounded-lg bg-[#F1F5F9] text-[#172638] text-xs font-medium border border-[#E2E8F0]"
                      >
                        {opt.program_name || opt.qualification_name}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="space-y-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-[#64748B] flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5 text-[#168C89]" />
                    Eligibility &amp; Availability
                  </span>
                  <p className="text-xs text-[#334155] leading-relaxed">
                    {rec.formal_eligibility.summary_reason}
                  </p>
                  {rec.formal_eligibility.missing_requirements.length > 0 && (
                    <p className="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-lg p-2">
                      <strong>Check:</strong> {rec.formal_eligibility.missing_requirements.join('; ')}
                    </p>
                  )}
                  {rec.formal_eligibility.unverified_items.length > 0 && (
                    <p className="text-[11px] text-amber-800 bg-amber-50 border border-amber-200 rounded-lg p-2">
                      <strong>Verify at admission:</strong> {rec.formal_eligibility.unverified_items.join('; ')}
                    </p>
                  )}
                </div>
              </div>

              {/* Footer Actions */}
              <div className="pt-3 border-t border-[#F1F5F9] flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2 flex-wrap">
                  <Button
                    type="button"
                    variant={isCompared ? 'primary' : 'outline'}
                    size="sm"
                    leftIcon={isCompared ? <CheckCircle2 className="w-3.5 h-3.5" /> : <GitCompare className="w-3.5 h-3.5" />}
                    onClick={() => toggleCompare(rec.pathway_id)}
                  >
                    {isCompared ? 'Selected to Compare' : 'Compare'}
                  </Button>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => onInspectPathway(rec.pathway_id)}
                  >
                    Inspect Full Pathway &amp; Careers
                  </Button>
                </div>

                {rec.official_source_url && (
                  <a
                    href={rec.official_source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-bold text-[#168C89] hover:underline"
                  >
                    <span>Official Source ({rec.formal_eligibility.applicable_academic_year || '2026-27'})</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                )}
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
};

export default PathwayDashboard;
