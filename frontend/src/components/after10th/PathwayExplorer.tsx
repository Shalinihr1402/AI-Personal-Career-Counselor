import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  Compass,
  ExternalLink,
  GitBranch,
  GraduationCap,
  Layers,
  Loader2,
  Search,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import {
  CATEGORY_LABELS,
  fetchAfter10thPathwayDetail,
  fetchAfter10thPathways,
  fetchCareerRoutesFrom10th,
  formatVerificationLabel,
  type CareerRoutesResponse,
  type PathwayCategory,
  type PathwayCombination,
  type PathwayDetailResponse,
} from '../../lib/after10th';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader } from '../ui/Card';

interface PathwayExplorerProps {
  initialMode?: 'career_routes' | 'browse_pathways';
  initialCareerQuery?: string;
  initialPathwayId?: string;
  suggestedCareers?: string[];
}

const SAMPLE_CAREER_CHIPS = [
  'Software Developers',
  'Physicians',
  'Accountants and Auditors',
  'Mechanical Engineers',
  'Electricians',
  'Psychologists, All Other',
];

const CATEGORY_TABS: Array<{ id: '' | PathwayCategory; label: string }> = [
  { id: '', label: 'All Pathways' },
  { id: 'puc_science', label: 'PUC Science' },
  { id: 'puc_commerce', label: 'PUC Commerce' },
  { id: 'puc_arts', label: 'PUC Arts' },
  { id: 'polytechnic_diploma', label: 'Polytechnic Diploma' },
  { id: 'iti_vocational', label: 'ITI Trades' },
  { id: 'vocational_nsqf', label: 'Vocational NSQF' },
  { id: 'sports_education', label: 'Sports Education' },
];

export const PathwayExplorer: React.FC<PathwayExplorerProps> = ({
  initialMode = 'career_routes',
  initialCareerQuery = 'Software Developers',
  initialPathwayId = '',
  suggestedCareers = [],
}) => {
  const [mode, setMode] = useState<'career_routes' | 'browse_pathways'>(initialMode);
  const [careerQuery, setCareerQuery] = useState(initialCareerQuery || 'Software Developers');
  const [routesLoading, setRoutesLoading] = useState(false);
  const [routesError, setRoutesError] = useState<string | null>(null);
  const [routesData, setRoutesData] = useState<CareerRoutesResponse | null>(null);

  const [selectedCategory, setSelectedCategory] = useState<'' | PathwayCategory>('');
  const [combinations, setCombinations] = useState<PathwayCombination[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(false);
  const [catalogError, setCatalogError] = useState<string | null>(null);

  const [selectedPathwayId, setSelectedPathwayId] = useState<string>(initialPathwayId);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailData, setDetailData] = useState<PathwayDetailResponse | null>(null);
  const [detailError, setDetailError] = useState<string | null>(null);

  useEffect(() => {
    if (initialCareerQuery) {
      setCareerQuery(initialCareerQuery);
      setMode('career_routes');
    }
  }, [initialCareerQuery]);

  useEffect(() => {
    if (initialPathwayId) {
      setSelectedPathwayId(initialPathwayId);
      setMode('browse_pathways');
    }
  }, [initialPathwayId]);

  const loadCareerRoutes = async (targetCareer: string) => {
    const clean = targetCareer.trim();
    if (!clean) return;
    setRoutesLoading(true);
    setRoutesError(null);
    try {
      const res = await fetchCareerRoutesFrom10th(clean, 'KA', 8);
      setRoutesData(res);
    } catch (err) {
      setRoutesData(null);
      setRoutesError(err instanceof Error ? err.message : 'Unable to fetch career routes.');
    } finally {
      setRoutesLoading(false);
    }
  };

  useEffect(() => {
    if (mode === 'career_routes' && careerQuery) {
      void loadCareerRoutes(careerQuery);
    }
  }, [mode, careerQuery]);

  useEffect(() => {
    if (mode !== 'browse_pathways') return;
    let cancelled = false;
    setCatalogLoading(true);
    setCatalogError(null);
    fetchAfter10thPathways('KA', selectedCategory || undefined)
      .then((res) => {
        if (cancelled) return;
        setCombinations(res.combinations || []);
        if (res.combinations.length > 0) {
          setSelectedPathwayId((prev) => prev || res.combinations[0].pathway_id);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setCatalogError(err instanceof Error ? err.message : 'Unable to load pathways catalogue.');
        }
      })
      .finally(() => {
        if (!cancelled) setCatalogLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [mode, selectedCategory]);

  useEffect(() => {
    if (mode !== 'browse_pathways' || !selectedPathwayId) return;
    let cancelled = false;
    setDetailLoading(true);
    setDetailError(null);
    fetchAfter10thPathwayDetail(selectedPathwayId, 16)
      .then((res) => {
        if (!cancelled) setDetailData(res);
      })
      .catch((err) => {
        if (!cancelled) setDetailError(err instanceof Error ? err.message : 'Unable to load pathway details.');
      })
      .finally(() => {
        if (!cancelled) setDetailLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [mode, selectedPathwayId]);

  const quickChips = Array.from(new Set([...suggestedCareers, ...SAMPLE_CAREER_CHIPS])).slice(0, 8);

  return (
    <div className="space-y-6">
      {/* Mode Switcher */}
      <Card padding="sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-extrabold text-[#172638]">
              Interactive 10th-to-Career Pathway Explorer
            </h3>
            <p className="text-xs text-[#64748B]">
              Trace all verified routes from 10th standard to any future career, or browse every Karnataka stream &amp; course.
            </p>
          </div>
          <div className="flex bg-[#F1F5F9] p-1 rounded-xl shrink-0" role="tablist" aria-label="Explorer mode">
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'career_routes'}
              onClick={() => setMode('career_routes')}
              className={`px-3.5 py-2 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                mode === 'career_routes'
                  ? 'bg-[#142B4A] text-white shadow-2xs'
                  : 'text-[#64748B] hover:text-[#172638]'
              }`}
            >
              <GitBranch className="w-3.5 h-3.5" />
              <span>Trace Career Routes</span>
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'browse_pathways'}
              onClick={() => setMode('browse_pathways')}
              className={`px-3.5 py-2 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                mode === 'browse_pathways'
                  ? 'bg-[#142B4A] text-white shadow-2xs'
                  : 'text-[#64748B] hover:text-[#172638]'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              <span>Browse Karnataka Streams</span>
            </button>
          </div>
        </div>
      </Card>

      {/* MODE A: TRACE ROUTES TO A CAREER */}
      {mode === 'career_routes' && (
        <div className="space-y-5">
          <Card padding="md">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                void loadCareerRoutes(careerQuery);
              }}
              className="flex flex-col sm:flex-row gap-2.5"
            >
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-[#94A3B8] absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={careerQuery}
                  onChange={(e) => setCareerQuery(e.target.value)}
                  placeholder="Enter a career role or slug (e.g. Software Developers, Physicians, Electricians)"
                  aria-label="Search career route from 10th"
                  className="w-full rounded-xl border border-[#E2E8F0] pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                />
              </div>
              <Button type="submit" variant="teal" isLoading={routesLoading}>
                Show Routes from 10th
              </Button>
            </form>

            <div className="flex flex-wrap items-center gap-2 mt-3">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">Try:</span>
              {quickChips.map((chip) => (
                <button
                  key={chip}
                  type="button"
                  onClick={() => setCareerQuery(chip)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-semibold border transition-all cursor-pointer ${
                    careerQuery.toLowerCase() === chip.toLowerCase()
                      ? 'bg-[#EAF5F4] text-[#168C89] border-[#168C89]'
                      : 'bg-white text-[#475569] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                  }`}
                >
                  {chip}
                </button>
              ))}
            </div>
          </Card>

          {routesLoading && (
            <Card padding="lg" className="text-center">
              <Loader2 className="w-7 h-7 animate-spin text-[#168C89] mx-auto mb-2" />
              <p className="text-sm font-semibold text-[#475569]">Tracing verified education pathways...</p>
            </Card>
          )}

          {routesError && !routesLoading && (
            <Card padding="md" className="border-amber-200 bg-amber-50">
              <div className="flex items-start gap-3 text-sm text-amber-950">
                <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                <div>
                  <p className="font-bold">Could not load routes for &quot;{careerQuery}&quot;</p>
                  <p className="text-xs mt-1">{routesError}</p>
                </div>
              </div>
            </Card>
          )}

          {routesData && !routesLoading && (
            <div className="space-y-4">
              {/* Career Rule Summary */}
              <Card padding="md" className="border-[#C5E6E4] bg-[#F8FCFB]">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <Badge variant="navy" size="xs">{routesData.career_field || 'Career Direction'}</Badge>
                      {routesData.is_mandatory_statutory && (
                        <Badge variant="warning" size="xs">Statutory Stream Required</Badge>
                      )}
                      <Badge variant="brand" size="xs">{routesData.total_routes_found} Verified Routes</Badge>
                    </div>
                    <h4 className="text-lg sm:text-xl font-extrabold text-[#172638] mt-1.5">
                      How to reach: {routesData.career_title}
                    </h4>
                    {routesData.statutory_note && (
                      <p className="text-xs sm:text-sm text-amber-900 bg-amber-50 border border-amber-200 rounded-xl px-3 py-2 mt-2">
                        <strong>Mandatory Rule:</strong> {routesData.statutory_note}
                      </p>
                    )}
                  </div>
                </div>
              </Card>

              {/* Flowchart Route Cards */}
              {routesData.routes.map((route, idx) => {
                const ver = formatVerificationLabel(route.verification_status);
                return (
                  <Card key={route.route_id} padding="md">
                    <div className="flex flex-wrap items-center justify-between gap-2 pb-3 mb-4 border-b border-[#E2E8F0]">
                      <div className="flex items-center gap-2 flex-wrap">
                        <Badge variant="navy" size="xs">Route {idx + 1}</Badge>
                        <span className="text-sm sm:text-base font-extrabold text-[#172638]">
                          Start via {route.starting_pathway_name}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant={ver.variant} size="xs">{ver.label}</Badge>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setSelectedPathwayId(route.starting_pathway_id);
                            setMode('browse_pathways');
                          }}
                        >
                          View Stream Details
                        </Button>
                      </div>
                    </div>

                    {/* Responsive Visual Flowchart Steps */}
                    <div className="flex flex-col lg:flex-row items-stretch gap-2.5 overflow-x-auto pb-1">
                      {route.steps.map((st, sIdx) => (
                        <React.Fragment key={`${route.route_id}-${sIdx}`}>
                          <div className="flex-1 min-w-[180px] rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] p-3 flex flex-col justify-between">
                            <div>
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[#168C89] block">
                                {st.stage}
                              </span>
                              <p className="text-xs sm:text-sm font-extrabold text-[#172638] mt-1">
                                {st.title}
                              </p>
                              {st.details && (
                                <p className="text-[11px] text-[#475569] mt-1 leading-relaxed">{st.details}</p>
                              )}
                            </div>
                            <div className="mt-2 pt-2 border-t border-[#E2E8F0]/70 flex items-center justify-between text-[10px] text-[#64748B]">
                              <span>{st.duration || 'Standard track'}</span>
                              {st.entrances_or_exams.length > 0 && (
                                <span className="font-bold text-[#142B4A] truncate max-w-[120px]">
                                  {st.entrances_or_exams.join(', ')}
                                </span>
                              )}
                            </div>
                          </div>
                          {sIdx < route.steps.length - 1 && (
                            <div className="flex items-center justify-center text-[#168C89] py-1 lg:py-0">
                              <ArrowRight className="w-4 h-4 rotate-90 lg:rotate-0 shrink-0" />
                            </div>
                          )}
                        </React.Fragment>
                      ))}
                    </div>

                    {/* Entrances & Unverified Notices */}
                    <div className="mt-4 pt-3 border-t border-[#F1F5F9] flex flex-wrap items-center justify-between gap-2 text-xs text-[#475569]">
                      <div>
                        <span className="font-bold text-[#172638]">Key Entrances / Exams: </span>
                        {route.entrances_and_exams.length > 0 ? route.entrances_and_exams.join(' · ') : 'Direct merit / Institutional'}
                      </div>
                      {route.unverified_items.length > 0 && (
                        <span className="text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-2.5 py-1 text-[11px]">
                          <strong>Verify:</strong> {route.unverified_items.join('; ')}
                        </span>
                      )}
                    </div>
                  </Card>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* MODE B: BROWSE VERIFIED KARNATAKA STREAMS */}
      {mode === 'browse_pathways' && (
        <div className="space-y-5">
          {/* Category Filter Pills */}
          <div className="flex flex-wrap gap-2" role="tablist" aria-label="Filter pathway category">
            {CATEGORY_TABS.map((tab) => {
              const active = selectedCategory === tab.id;
              return (
                <button
                  key={tab.id || 'all'}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setSelectedCategory(tab.id)}
                  className={`px-3.5 py-2 rounded-xl text-xs font-bold border transition-all cursor-pointer ${
                    active
                      ? 'bg-[#142B4A] text-white border-[#142B4A]'
                      : 'bg-white text-[#475569] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>

          {catalogError && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              {catalogError}
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
            {/* Left List */}
            <Card padding="sm" className="lg:col-span-5 max-h-[600px] overflow-y-auto space-y-2">
              {catalogLoading ? (
                <div className="py-10 text-center text-sm text-[#64748B]">Loading Karnataka pathways...</div>
              ) : combinations.length === 0 ? (
                <div className="py-10 text-center text-sm text-[#64748B]">No pathways in this category.</div>
              ) : (
                combinations.map((c) => {
                  const selected = c.pathway_id === selectedPathwayId;
                  return (
                    <button
                      key={c.pathway_id}
                      type="button"
                      onClick={() => setSelectedPathwayId(c.pathway_id)}
                      className={`w-full text-left p-3 rounded-xl border transition-all cursor-pointer ${
                        selected
                          ? 'bg-[#EAF5F4] border-[#168C89]'
                          : 'bg-white border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-bold text-[#168C89]">
                          {c.code} · {CATEGORY_LABELS[c.category] || c.category}
                        </span>
                        <span className="text-[11px] text-[#64748B]">{c.duration}</span>
                      </div>
                      <p className="text-sm font-bold text-[#172638] mt-1">{c.course_or_stream_name}</p>
                    </button>
                  );
                })
              )}
            </Card>

            {/* Right Detail Panel */}
            <Card padding="md" className="lg:col-span-7">
              {detailLoading ? (
                <div className="py-12 text-center">
                  <Loader2 className="w-6 h-6 animate-spin text-[#168C89] mx-auto mb-2" />
                  <p className="text-xs text-[#64748B]">Loading verified stream details...</p>
                </div>
              ) : detailError ? (
                <div className="rounded-xl bg-rose-50 border border-rose-200 p-4 text-sm text-rose-800">
                  {detailError}
                </div>
              ) : detailData ? (
                <div className="space-y-5">
                  <CardHeader
                    eyebrow={`${CATEGORY_LABELS[detailData.pathway.category] || detailData.pathway.category} · ${detailData.pathway.code}`}
                    title={detailData.pathway.course_or_stream_name}
                    subtitle={`Duration: ${detailData.pathway.duration} · Entry: ${detailData.pathway.entry_qualification}`}
                    badge={
                      <Badge
                        variant={formatVerificationLabel(detailData.pathway.verification_status).variant}
                        size="xs"
                        icon={
                          detailData.pathway.verification_status === 'verified_official' ? (
                            <ShieldCheck className="w-3 h-3" />
                          ) : (
                            <ShieldAlert className="w-3 h-3" />
                          )
                        }
                      >
                        {formatVerificationLabel(detailData.pathway.verification_status).label}
                      </Badge>
                    }
                  />

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                    <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3.5">
                      <span className="font-bold text-[#172638] flex items-center gap-1.5 mb-2">
                        <BookOpen className="w-3.5 h-3.5 text-[#168C89]" />
                        Subjects / Specialization
                      </span>
                      <ul className="space-y-1 text-[#334155]">
                        {detailData.pathway.subjects_or_specialization.map((s) => (
                          <li key={s}>• {s}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3.5">
                      <span className="font-bold text-[#172638] flex items-center gap-1.5 mb-2">
                        <Compass className="w-3.5 h-3.5 text-[#168C89]" />
                        Eligibility &amp; Availability
                      </span>
                      <p className="text-[#334155] leading-relaxed">
                        {detailData.pathway.eligibility_requirements?.summary_text ||
                          detailData.pathway.eligibility_requirements?.availability_note ||
                          'Verify institution-specific cutoff rules.'}
                      </p>
                      {(detailData.pathway.eligibility_requirements?.unverified_items?.length ?? 0) > 0 && (
                        <p className="mt-2 text-amber-800 bg-amber-50 border border-amber-200 rounded-lg p-2">
                          <strong>Unverified locally:</strong>{' '}
                          {detailData.pathway.eligibility_requirements.unverified_items?.join('; ')}
                        </p>
                      )}
                    </div>
                  </div>

                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-[#64748B] flex items-center gap-1.5 mb-2">
                      <GraduationCap className="w-3.5 h-3.5 text-[#168C89]" />
                      Possible Next Qualifications ({detailData.further_education_options.length})
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {detailData.further_education_options.map((opt) => (
                        <Badge key={opt.id} variant="outline" size="xs">
                          {opt.program_name || opt.qualification_name}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  <div>
                    <span className="text-xs font-bold uppercase tracking-wider text-[#64748B] block mb-2">
                      Compatible Future Careers (Click to Trace Routes)
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {detailData.compatible_future_careers.slice(0, 12).map((c) => (
                        <button
                          key={c.slug}
                          type="button"
                          onClick={() => {
                            setCareerQuery(c.slug || c.title);
                            setMode('career_routes');
                          }}
                          className="px-2.5 py-1 rounded-lg bg-[#EAF5F4] text-[#142B4A] hover:bg-[#168C89] hover:text-white text-xs font-semibold border border-[#C5E6E4] transition-colors cursor-pointer"
                        >
                          {c.title}
                        </button>
                      ))}
                    </div>
                  </div>

                  {detailData.pathway.official_source_url && (
                    <a
                      href={detailData.pathway.official_source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-bold text-[#168C89] hover:underline"
                    >
                      <span>
                        Official Portal ({detailData.pathway.applicable_academic_year || '2026-27'})
                      </span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>
              ) : (
                <div className="py-12 text-center text-sm text-[#64748B]">
                  Select a Karnataka stream or course from the list to view full verified details.
                </div>
              )}
            </Card>
          </div>
        </div>
      )}
    </div>
  );
};

export default PathwayExplorer;
