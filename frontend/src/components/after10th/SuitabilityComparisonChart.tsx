import React, { useState } from 'react';
import { BarChart3, CheckCircle2, HelpCircle } from 'lucide-react';
import { CATEGORY_LABELS, type StreamRecommendation } from '../../lib/after10th';
import { Card, CardHeader } from '../ui/Card';
import { Badge } from '../ui/Badge';

interface SuitabilityComparisonChartProps {
  recommendations: StreamRecommendation[];
}

const FACTORS: Array<{
  key: 'm_interests' | 'm_skills' | 'm_fav_subjects' | 'm_learning_style' | 'm_aspirations';
  label: string;
  weight: number;
  color: string;
}> = [
  { key: 'm_interests', label: 'Interests', weight: 30, color: '#168C89' },
  { key: 'm_skills', label: 'Skills & Strengths', weight: 25, color: '#142B4A' },
  { key: 'm_fav_subjects', label: 'Favourite Subjects', weight: 20, color: '#2563EB' },
  { key: 'm_learning_style', label: 'Learning Style', weight: 15, color: '#0EA5E9' },
  { key: 'm_aspirations', label: 'Career Idea / Openness', weight: 10, color: '#8B5CF6' },
];

export const SuitabilityComparisonChart: React.FC<SuitabilityComparisonChartProps> = ({
  recommendations,
}) => {
  const [selectedId, setSelectedId] = useState<string>(recommendations[0]?.pathway_id || '');
  const active =
    recommendations.find((r) => r.pathway_id === selectedId) || recommendations[0] || null;

  if (recommendations.length === 0) {
    return null;
  }

  return (
    <Card padding="md">
      <CardHeader
        eyebrow="Visual Comparison"
        title="Stream Suitability vs. Academic Readiness Chart"
        subtitle="Personal Suitability measures how well a stream fits you; Academic Readiness reflects your 10th subject marks separately."
        icon={<BarChart3 className="w-5 h-5 text-[#168C89]" />}
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Ranked Bar Chart across Top Pathways */}
        <div className="lg:col-span-7 space-y-3" role="list" aria-label="Stream suitability and readiness comparison">
          {recommendations.map((rec, index) => {
            const isSelected = active?.pathway_id === rec.pathway_id;
            const readinessScore = rec.academic_readiness.score;
            return (
              <button
                key={rec.pathway_id}
                type="button"
                onClick={() => setSelectedId(rec.pathway_id)}
                className={`w-full text-left p-3.5 rounded-xl border transition-all cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                  isSelected
                    ? 'bg-[#EAF5F4]/60 border-[#168C89] shadow-2xs'
                    : 'bg-[#F8FAFC] border-[#E2E8F0] hover:bg-white'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="min-w-0">
                    <span className="text-xs font-bold text-[#64748B] mr-1.5">#{index + 1}</span>
                    <span className="text-sm font-bold text-[#172638]">{rec.pathway_name}</span>
                    <span className="text-[11px] text-[#64748B] ml-2">
                      ({CATEGORY_LABELS[rec.category] || rec.category})
                    </span>
                  </div>
                  <Badge
                    variant={
                      rec.match_category === 'Strong Fit'
                        ? 'success'
                        : rec.match_category === 'Good Alternative Fit'
                          ? 'brand'
                          : 'neutral'
                    }
                    size="xs"
                  >
                    {rec.match_category}
                  </Badge>
                </div>

                {/* Personal Suitability Bar */}
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2 text-xs">
                    <span className="w-28 shrink-0 text-[#334155] font-semibold">Personal Fit</span>
                    <div className="flex-1 h-2.5 bg-[#E2E8F0] rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-[#168C89] transition-all duration-500"
                        style={{ width: `${Math.min(100, Math.max(0, rec.suitability_score))}%` }}
                      />
                    </div>
                    <span className="w-14 text-right font-mono font-bold text-[#142B4A]">
                      {rec.suitability_score.toFixed(1)}%
                    </span>
                  </div>

                  {/* Academic Readiness Bar (Kept visually distinct!) */}
                  <div className="flex items-center gap-2 text-xs">
                    <span className="w-28 shrink-0 text-[#64748B] font-medium">Marks Readiness</span>
                    <div className="flex-1 h-2 bg-[#E2E8F0] rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-[#142B4A]/80 transition-all duration-500"
                        style={{ width: `${readinessScore !== null ? Math.min(100, Math.max(0, readinessScore)) : 0}%` }}
                      />
                    </div>
                    <span className="w-14 text-right font-mono text-[11px] font-semibold text-[#475569]">
                      {readinessScore !== null ? `${readinessScore.toFixed(0)}%` : 'N/A'}
                    </span>
                  </div>
                </div>
              </button>
            );
          })}
        </div>

        {/* Right: Detailed Factor Breakdown for Selected Stream */}
        {active && (
          <div className="lg:col-span-5 rounded-2xl border border-[#E2E8F0] bg-[#F8FAFC] p-5 space-y-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-[#168C89] block">
                  Why Score Is {active.suitability_score}%
                </span>
                <h4 className="text-base font-extrabold text-[#172638] mt-0.5">
                  {active.pathway_name}
                </h4>
              </div>
              <CheckCircle2 className="w-5 h-5 text-[#168C89] shrink-0" />
            </div>

            <div className="space-y-3">
              {FACTORS.map((f) => {
                const rawFactor = Number(active.breakdown[f.key] ?? 0);
                const pctOfFactor = Math.round(rawFactor * 100);
                const pointsEarned = Math.round(rawFactor * f.weight * 10) / 10;
                return (
                  <div key={f.key} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-[#172638]">
                        {f.label} <span className="text-[#64748B]">({f.weight}% max)</span>
                      </span>
                      <span className="font-mono font-bold text-[#142B4A]">
                        +{pointsEarned} pts <span className="text-[#64748B] font-normal">({pctOfFactor}%)</span>
                      </span>
                    </div>
                    <div className="h-2 bg-[#E2E8F0] rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{ width: `${pctOfFactor}%`, backgroundColor: f.color }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="rounded-xl bg-white border border-[#E2E8F0] p-3 text-xs text-[#475569] flex items-start gap-2">
              <HelpCircle className="w-4 h-4 text-[#168C89] shrink-0 mt-0.5" />
              <p>
                <strong>Readiness Note:</strong> {active.academic_readiness.band} — {active.academic_readiness.note}
              </p>
            </div>
          </div>
        )}
      </div>
    </Card>
  );
};

export default SuitabilityComparisonChart;
