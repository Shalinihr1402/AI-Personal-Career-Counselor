import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowLeft,
  BarChart3,
  BrainCircuit,
  Briefcase,
  Compass,
  Edit3,
  FileText,
  GitBranch,
  GraduationCap,
  Info,
  RotateCcw,
  ShieldCheck,
} from 'lucide-react';
import AppHeader from '../components/AppHeader';
import AppFooter from '../components/AppFooter';
import AssessmentWizard from '../components/after10th/AssessmentWizard';
import SuitabilityComparisonChart from '../components/after10th/SuitabilityComparisonChart';
import PathwayDashboard from '../components/after10th/PathwayDashboard';
import CareerCompatibilityView from '../components/after10th/CareerCompatibilityView';
import PathwayExplorer from '../components/after10th/PathwayExplorer';
import IntegratedGuidanceReportView from '../components/after10th/IntegratedGuidanceReportView';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { useAuth } from '../context/AuthContext';
import {
  clearAfter10thStorage,
  createEmptyAfter10thAssessment,
  generateAfter10thGuidanceReport,
  loadAfter10thDraft,
  loadLatestAfter10thReport,
  saveAfter10thDraft,
  saveLatestAfter10thReport,
  type After10thAssessmentInput,
  type IntegratedGuidanceReport,
} from '../lib/after10th';

type ResultTab = 'streams' | 'careers' | 'explorer' | 'report';

const RESULT_TABS: Array<{ id: ResultTab; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: 'streams', label: 'Streams & Charts', icon: BarChart3 },
  { id: 'careers', label: 'Future Careers', icon: Briefcase },
  { id: 'explorer', label: 'Pathway Explorer', icon: GitBranch },
  { id: 'report', label: 'Full Report (A–J)', icon: FileText },
];

const After10thGuidance: React.FC = () => {
  const { user } = useAuth();

  const [assessment, setAssessment] = useState<After10thAssessmentInput>(
    () => loadAfter10thDraft() || createEmptyAfter10thAssessment(),
  );
  const [report, setReport] = useState<IntegratedGuidanceReport | null>(
    () => loadLatestAfter10thReport(),
  );
  const [viewMode, setViewMode] = useState<'assessment' | 'results' | 'browse'>(() =>
    loadLatestAfter10thReport() ? 'results' : 'assessment',
  );
  const [wizardInitialStep, setWizardInitialStep] = useState(0);
  const [activeTab, setActiveTab] = useState<ResultTab>('streams');
  const [explorerCareerQuery, setExplorerCareerQuery] = useState('Software Developers');
  const [explorerPathwayId, setExplorerPathwayId] = useState('');
  const [explorerMode, setExplorerMode] = useState<'career_routes' | 'browse_pathways'>('career_routes');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  useEffect(() => {
    saveAfter10thDraft(assessment);
  }, [assessment]);

  useEffect(() => {
    document.title = 'AI Personal Career Counselor — Career Guidance Dashboard';
  }, []);

  const handleSubmitReport = async () => {
    setIsSubmitting(true);
    setSubmitError(null);
    try {
      const res = await generateAfter10thGuidanceReport(assessment, {
        streamLimit: 8,
        careerLimit: 6,
        includeCareerEngine: true,
      });
      setReport(res);
      saveLatestAfter10thReport(res);
      setViewMode('results');
      setActiveTab('streams');
    } catch (err) {
      setSubmitError(
        err instanceof Error
          ? err.message
          : 'Unable to reach the guidance API. Please check your connection and try again.',
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleResetAll = () => {
    clearAfter10thStorage();
    setAssessment(createEmptyAfter10thAssessment());
    setReport(null);
    setSubmitError(null);
    setWizardInitialStep(0);
    setViewMode('assessment');
  };

  const handleInspectPathway = (pathwayId: string) => {
    setExplorerMode('browse_pathways');
    setExplorerPathwayId(pathwayId);
    setActiveTab('explorer');
    setViewMode('results');
  };

  const handleExploreCareerRoutes = (careerIdentifier: string) => {
    setExplorerMode('career_routes');
    setExplorerCareerQuery(careerIdentifier);
    setActiveTab('explorer');
    setViewMode('results');
  };

  const jumpToMissingSection = () => {
    const missing = report?.evidence_coverage?.missing_sections || [];
    if (missing.includes('subject_marks') || missing.includes('subject_preferences')) {
      setWizardInitialStep(1);
    } else if (
      missing.includes('interests') ||
      missing.includes('skills_and_strengths') ||
      missing.includes('learning_preferences')
    ) {
      setWizardInitialStep(2);
    } else if (missing.includes('career_aspirations_or_unsure_flag')) {
      setWizardInitialStep(3);
    } else {
      setWizardInitialStep(4);
    }
    setViewMode('assessment');
  };

  return (
    <div className="min-h-screen bg-[#F5F8FC] font-sans flex flex-col text-[#172638]">
      {user ? (
        <AppHeader />
      ) : (
        <header className="bg-white border-b border-[#E2E8F0] sticky top-0 z-40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-3">
            <Link to="/" className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-[#142B4A] text-white flex items-center justify-center">
                <BrainCircuit className="w-5 h-5 text-[#168C89]" />
              </div>
              <div>
                <span className="font-extrabold text-sm text-[#172638] block">
                  AI Personal Career Counselor
                </span>
                <span className="text-[11px] text-[#64748B] block -mt-0.5">
                  Education Pathways &amp; Career Guidance
                </span>
              </div>
            </Link>

            <div className="flex items-center gap-2.5">
              <Link
                to="/"
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#64748B] hover:text-[#142B4A] px-3 py-2 rounded-xl"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                <span>Home</span>
              </Link>
              <Link
                to="/login"
                className="bg-[#142B4A] hover:bg-[#0E1F36] text-white px-4 py-2 rounded-xl text-xs font-bold transition-colors"
              >
                Sign In
              </Link>
            </div>
          </div>
        </header>
      )}

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-7 sm:py-9 w-full flex-1 space-y-6">
        {/* Top Hero Strip */}
        <div className="rounded-3xl bg-gradient-to-br from-[#0B1930] via-[#142B4A] to-[#0E2A3A] text-white p-6 sm:p-8 shadow-lg">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5">
            <div className="max-w-2xl space-y-2">
              <div className="flex items-center gap-2 flex-wrap">
                <Badge variant="brand" size="xs" icon={<GraduationCap className="w-3.5 h-3.5" />}>
                  AI Personal Career Counselor
                </Badge>
                <Badge variant="outline" size="xs" className="!bg-white/10 !text-teal-200 !border-white/20">
                  10th Completed Flow Active · More Levels Planned
                </Badge>
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                Career Guidance Dashboard
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                Explore personalized education pathways and future career matches tailored to your stage of study—even if you are still exploring your long-term goal.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 shrink-0">
              <Button
                type="button"
                variant={viewMode === 'assessment' ? 'teal' : 'outline'}
                size="sm"
                leftIcon={<Edit3 className="w-3.5 h-3.5" />}
                onClick={() => setViewMode('assessment')}
              >
                {report ? 'Edit Assessment' : 'Start Assessment'}
              </Button>
              {report && (
                <Button
                  type="button"
                  variant={viewMode === 'results' ? 'teal' : 'outline'}
                  size="sm"
                  leftIcon={<BarChart3 className="w-3.5 h-3.5" />}
                  onClick={() => setViewMode('results')}
                >
                  View My Results
                </Button>
              )}
              <Button
                type="button"
                variant={viewMode === 'browse' ? 'teal' : 'outline'}
                size="sm"
                leftIcon={<Compass className="w-3.5 h-3.5" />}
                onClick={() => setViewMode('browse')}
              >
                Browse Karnataka Catalogue
              </Button>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="!text-slate-300 hover:!text-white hover:!bg-white/10"
                leftIcon={<RotateCcw className="w-3.5 h-3.5" />}
                onClick={handleResetAll}
              >
                Reset
              </Button>
            </div>
          </div>
        </div>

        {/* Mode 1: Assessment Intake Wizard */}
        {viewMode === 'assessment' && (
          <AssessmentWizard
            value={assessment}
            onChange={setAssessment}
            onSubmitReport={() => void handleSubmitReport()}
            isSubmitting={isSubmitting}
            submitError={submitError}
            initialStep={wizardInitialStep}
          />
        )}

        {/* Mode 2: Direct Pathway Explorer Catalogue (No assessment needed to browse verified pathways) */}
        {viewMode === 'browse' && (
          <PathwayExplorer
            initialMode="browse_pathways"
            initialCareerQuery={explorerCareerQuery}
          />
        )}

        {/* Mode 3: Guidance Results Experience */}
        {viewMode === 'results' && report && (
          <div className="space-y-6">
            {/* Provisional Recommendation Safeguard Warning */}
            {report.is_provisional && (
              <div
                role="status"
                className="rounded-2xl border-2 border-amber-300 bg-amber-50 p-4 sm:p-5 text-amber-950 flex flex-col md:flex-row md:items-center justify-between gap-4"
              >
                <div className="flex items-start gap-3">
                  <AlertTriangle className="w-6 h-6 text-amber-600 shrink-0 mt-0.5" />
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <h2 className="text-sm sm:text-base font-extrabold">
                        Provisional Recommendation ({Math.round(report.completeness_ratio * 100)}% Assessment Evidence)
                      </h2>
                      <Badge variant="warning" size="xs">
                        {report.reliability_level.toUpperCase()}
                      </Badge>
                    </div>
                    <p className="text-xs sm:text-sm mt-1 leading-relaxed">
                      {report.provisional_reason}
                    </p>
                    {report.missing_evidence_warnings.length > 0 && (
                      <ul className="mt-2 list-disc pl-5 text-xs space-y-0.5 text-amber-900">
                        {report.missing_evidence_warnings.map((w) => (
                          <li key={w}>{w}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>
                <Button
                  type="button"
                  variant="primary"
                  size="sm"
                  onClick={jumpToMissingSection}
                  className="shrink-0"
                >
                  Complete Missing Sections
                </Button>
              </div>
            )}

            {/* Official Admission Disclaimer */}
            <div className="rounded-2xl border border-[#CBD5E1] bg-white px-4 py-3 text-xs text-[#475569] flex items-start gap-2.5">
              <Info className="w-4 h-4 text-[#168C89] shrink-0 mt-0.5" />
              <div>
                <span className="font-bold text-[#172638]">Official Guidance Notice: </span>
                {report.admission_disclaimer}
              </div>
            </div>

            {/* Empty / No Suitable Match State */}
            {report.no_suitable_pathway_found ? (
              <Card padding="lg" className="text-center space-y-3">
                <AlertTriangle className="w-10 h-10 text-amber-500 mx-auto" />
                <h2 className="text-lg font-extrabold text-[#172638]">
                  Not Enough Assessment Evidence to Rank Streams Yet
                </h2>
                <p className="text-sm text-[#64748B] max-w-lg mx-auto">
                  Please complete at least your interests, favourite subjects, or skills &amp; strengths so we can generate personalized recommendations without guessing.
                </p>
                <div className="pt-2">
                  <Button type="button" variant="teal" onClick={() => setViewMode('assessment')}>
                    Complete Assessment
                  </Button>
                </div>
              </Card>
            ) : (
              <>
                {/* Results Sub-Navigation Tabs */}
                <div
                  role="tablist"
                  aria-label="Guidance report views"
                  className="flex flex-wrap gap-2 bg-white p-2 rounded-2xl border border-[#E2E8F0] print:hidden"
                >
                  {RESULT_TABS.map((tab) => {
                    const Icon = tab.icon;
                    const active = activeTab === tab.id;
                    return (
                      <button
                        key={tab.id}
                        type="button"
                        role="tab"
                        aria-selected={active}
                        onClick={() => setActiveTab(tab.id)}
                        className={`flex-1 min-w-[140px] flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold transition-all cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                          active
                            ? 'bg-[#142B4A] text-white shadow-xs'
                            : 'text-[#64748B] hover:text-[#172638] hover:bg-[#F8FAFC]'
                        }`}
                      >
                        <Icon className={`w-4 h-4 ${active ? 'text-[#2ED1CE]' : 'text-[#168C89]'}`} />
                        <span>{tab.label}</span>
                      </button>
                    );
                  })}
                </div>

                {/* Tab Panels */}
                {activeTab === 'streams' && (
                  <div className="space-y-6">
                    <SuitabilityComparisonChart
                      recommendations={report.section_b_ranked_educational_pathways}
                    />
                    <PathwayDashboard
                      recommendations={report.section_b_ranked_educational_pathways}
                      onInspectPathway={handleInspectPathway}
                    />
                  </div>
                )}

                {activeTab === 'careers' && (
                  <CareerCompatibilityView
                    careers={report.section_g_future_career_recommendations}
                    riasecCode={report.section_a_student_profile_summary.riasec_code}
                    riasecScores={report.section_a_student_profile_summary.riasec_scores}
                    careerEngineSource={report.career_engine_source}
                    onExploreCareerRoutes={handleExploreCareerRoutes}
                  />
                )}

                {activeTab === 'explorer' && (
                  <PathwayExplorer
                    initialMode={explorerMode}
                    initialCareerQuery={explorerCareerQuery}
                    initialPathwayId={explorerPathwayId}
                    suggestedCareers={report.section_g_future_career_recommendations.map((c) => c.title)}
                  />
                )}

                {activeTab === 'report' && (
                  <IntegratedGuidanceReportView
                    report={report}
                    onExploreCareerRoutes={handleExploreCareerRoutes}
                  />
                )}
              </>
            )}

            {/* Stateless persistence transparency strip */}
            <div className="flex items-center justify-between flex-wrap gap-2 text-[11px] text-[#64748B] px-1">
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-[#168C89]" />
                Persistence mode: <strong className="text-[#172638]">{report.persistence_mode}</strong> (saved locally in this browser session)
              </span>
              <span>Catalogue state: {report.section_a_student_profile_summary.state_code} · Report v{report.report_version}</span>
            </div>
          </div>
        )}
      </main>

      <AppFooter />
    </div>
  );
};

export default After10thGuidance;
