import { API_BASE } from './api.ts';

export type SupportedEducationLevelId =
  | '10th_completed'
  | '12th_completed'
  | 'degree_completed'
  | 'masters_completed';

export interface EducationLevelModule {
  id: SupportedEducationLevelId;
  label: string;
  subtitle: string;
  supported: boolean;
  statusBadge: string;
}

export const EDUCATION_LEVEL_MODULES: EducationLevelModule[] = [
  {
    id: '10th_completed',
    label: '10th Completed',
    subtitle: 'Streams, Polytechnic Diploma, ITI, Vocational & future career guidance (Karnataka)',
    supported: true,
    statusBadge: 'Available Now',
  },
  {
    id: '12th_completed',
    label: '12th Completed',
    subtitle: 'Undergraduate degree, entrance & career path matching',
    supported: false,
    statusBadge: 'Coming Soon',
  },
  {
    id: 'degree_completed',
    label: 'Degree Completed',
    subtitle: 'Graduate specialization, certifications & industry transitions',
    supported: false,
    statusBadge: 'Coming Soon',
  },
  {
    id: 'masters_completed',
    label: "Master's Completed",
    subtitle: 'Advanced domain leadership, research & executive pathways',
    supported: false,
    statusBadge: 'Coming Soon',
  },
];

export type PathwayCategory =
  | 'puc_science'
  | 'puc_commerce'
  | 'puc_arts'
  | 'polytechnic_diploma'
  | 'iti_vocational'
  | 'vocational_nsqf'
  | 'sports_education'
  | 'other_recognized';

export interface After10thAssessmentInput {
  state_code: string;
  board: string;
  medium_of_instruction: string;
  subject_marks: Record<string, number>;
  aggregate_percentage?: number | null;
  favourite_subjects: string[];
  challenging_subjects: string[];
  interests:
    | {
        activities?: string[];
        topics?: string[];
        problems?: string[];
        hobbies?: string[];
      }
    | string[];
  activities: string[];
  topics_to_explore: string[];
  problems_enjoyed: string[];
  hobbies: string[];
  skills_and_strengths: Record<string, number | string> | string[];
  strengths: string[];
  learning_preferences: string[];
  aspirations?: {
    curious_careers?: string[];
    work_activities?: string[];
    work_orientations?: string[];
    unsure_about_career?: boolean;
  } | null;
  curious_careers: string[];
  work_activities_enjoyed: string[];
  preferred_work_orientations: string[];
  unsure_about_career: boolean;
  riasec_scores?: Record<'R' | 'I' | 'A' | 'S' | 'E' | 'C', number> | null;
}

export interface EvidenceCoverage {
  completeness_ratio: number;
  aspirations_state: 'explicit_goals' | 'explicitly_unsure' | 'missing';
  missing_sections: string[];
  missing_suitability_weight_pct: number;
  warnings: string[];
  reliability_level: 'complete' | 'provisional' | 'insufficient';
  is_provisional: boolean;
  provisional_reason: string | null;
}

export interface SuitabilityBreakdown {
  m_interests: number;
  m_skills: number;
  m_fav_subjects: number;
  m_learning_style: number;
  m_aspirations: number;
  aspirations_mode: string;
}

export interface AcademicReadiness {
  score: number | null;
  band: string;
  supporting_subjects: string[];
  attention_subjects: string[];
  note: string;
}

export interface FormalEligibility {
  pathway_id: string;
  formal_eligibility_status:
    | 'eligible_now'
    | 'conditionally_eligible'
    | 'requirements_to_verify'
    | 'not_eligible'
    | string;
  summary_reason: string;
  requirements_met: string[];
  missing_requirements: string[];
  institutional_availability: string;
  availability_note: string;
  verification_status: string;
  unverified_items: string[];
  official_source_url?: string | null;
  applicable_academic_year?: string;
}

export interface FutureEducationOption {
  id: string;
  program_name?: string;
  qualification_name?: string;
  program_level?: string;
  duration_years?: string;
  domain_family?: string;
  typical_entrances?: string[];
  official_source_url?: string | null;
  verified_date?: string;
  applicable_year?: string;
  entity_kind?: 'degree_program' | 'professional_qualification' | string;
}

export interface StreamRecommendation {
  pathway_id: string;
  parent_pathway_id: string;
  pathway_name: string;
  category: PathwayCategory | string;
  code: string;
  suitability_score: number;
  match_category: 'Strong Fit' | 'Good Alternative Fit' | 'Exploratory Fit' | string;
  breakdown: SuitabilityBreakdown;
  academic_readiness: AcademicReadiness;
  formal_eligibility: FormalEligibility;
  why_it_matches: string;
  matched_interests: string[];
  matched_strengths: string[];
  matched_favourite_subjects: string[];
  supporting_skills: string[];
  subjects_to_study: string[];
  duration: string;
  institutional_availability: string;
  availability_note: string;
  future_education_options: FutureEducationOption[];
  career_directions: string[];
  missing_evidence_warnings: string[];
  verification_status: string;
  official_source_url?: string | null;
}

export interface AssessmentValidationResponse {
  status: string;
  persistence_mode: string;
  normalized_profile: Record<string, unknown>;
  evidence_coverage: EvidenceCoverage;
  onet_matcher_payload_preview: Record<string, unknown>;
  admission_disclaimer: string;
}

export interface StreamRecommendationResponse {
  state_code: string;
  has_sufficient_evidence: boolean;
  no_suitable_pathway_found: boolean;
  is_provisional: boolean;
  reliability_level: 'complete' | 'provisional' | 'insufficient';
  completeness_ratio: number;
  missing_suitability_weight_pct?: number;
  provisional_reason: string | null;
  message: string;
  missing_evidence_warnings: string[];
  recommendations: StreamRecommendation[];
  evidence_coverage: EvidenceCoverage;
  admission_disclaimer: string;
}

export interface PathwaySummary {
  pathway_id: string;
  state_code: string;
  pathway_name: string;
  category: PathwayCategory | string;
  description?: string;
  duration?: string;
  official_source_url?: string | null;
  verification_status: string;
}

export interface PathwayCombination {
  pathway_id: string;
  parent_pathway_id: string;
  state_code: string;
  course_or_stream_name: string;
  code: string;
  category: PathwayCategory | string;
  entry_qualification: string;
  subjects_or_specialization: string[];
  duration: string;
  eligibility_requirements: {
    minimum_aggregate_percent?: number;
    required_10th_subjects?: string[];
    institutional_availability?: string;
    availability_note?: string;
    unverified_items?: string[];
    summary_text?: string;
  };
  learning_and_aptitude_profile?: Record<string, unknown>;
  possible_next_qualifications: string[];
  related_future_career_families: string[];
  official_source_url?: string | null;
  verification_date?: string;
  applicable_academic_year?: string;
  verification_status: string;
}

export interface PathwaysListResponse {
  state_code: string;
  category_filter: string | null;
  catalogue_metadata: Record<string, unknown>;
  pathway_count: number;
  combination_count: number;
  pathways: PathwaySummary[];
  combinations: PathwayCombination[];
  admission_disclaimer: string;
}

export interface PathwayDetailResponse {
  pathway_id: string;
  pathway: PathwayCombination;
  requirements_summary: Record<string, unknown>;
  further_education_options: FutureEducationOption[];
  verified_transitions: Array<{
    id?: string;
    from_id?: string;
    to_id?: string;
    transition_type?: string;
    conditions?: string;
    verification_status?: string;
    official_source_url?: string;
  }>;
  compatible_future_careers: Array<{
    title: string;
    slug: string;
    field?: string;
    soc_code?: string;
    salary_india?: Record<string, string>;
  }>;
  career_families: string[];
  admission_disclaimer: string;
}

export interface RouteStep {
  stage: string;
  entity_id: string;
  title: string;
  details: string;
  duration: string;
  entrances_or_exams: string[];
  verification_status: string;
}

export interface CareerRoute {
  route_id: string;
  route_type: string;
  starting_pathway_id: string;
  starting_pathway_name: string;
  target_career_slug: string;
  target_career_title: string;
  steps: RouteStep[];
  entrances_and_exams: string[];
  additional_qualifications: string[];
  institutional_availability: string;
  availability_note: string;
  verification_status: string;
  unverified_items: string[];
  official_sources: string[];
}

export interface CareerRoutesResponse {
  found: boolean;
  career_title: string;
  career_slug: string;
  soc_code?: string;
  career_field?: string;
  onet_typical_education?: string;
  is_mandatory_statutory: boolean;
  statutory_note?: string;
  required_10th_12th_constraint?: string;
  total_routes_found: number;
  routes: CareerRoute[];
  admission_disclaimer: string;
}

export interface FutureCareerRecommendation {
  rank: number;
  title: string;
  slug: string;
  field: string;
  riasec_code?: string;
  career_compatibility_score: number;
  why_it_matches: string | string[] | null;
  required_skills: string[];
  software_tools: string[];
  salary_india?: {
    entry?: string;
    fresher?: string;
    mid?: string;
    senior?: string;
  } | null;
  stage_note: string;
  possible_routes_count: number;
}

export interface EducationRequiredForCareer {
  career_title: string;
  career_slug: string;
  onet_typical_education?: string;
  is_mandatory_statutory: boolean;
  statutory_note?: string;
  required_10th_12th_constraint?: string;
  routes_from_10th: CareerRoute[];
}

export interface IntegratedGuidanceReport {
  report_version: string;
  persistence_mode: string;
  catalogue_metadata: Record<string, unknown>;
  has_sufficient_evidence: boolean;
  no_suitable_pathway_found: boolean;
  is_provisional: boolean;
  reliability_level: 'complete' | 'provisional' | 'insufficient';
  completeness_ratio: number;
  missing_suitability_weight_pct: number;
  provisional_reason: string | null;
  missing_evidence_warnings: string[];
  career_engine_source: string;
  evidence_coverage: EvidenceCoverage;
  admission_disclaimer: string;
  section_a_student_profile_summary: {
    state_code: string;
    board: string;
    medium_of_instruction: string;
    medium_supported_currently: boolean;
    medium_note: string | null;
    aggregate_percentage: number | null;
    subject_marks: Record<string, number>;
    favourite_subjects: string[];
    challenging_subjects: string[];
    interests: {
      activities_enjoyed: string[];
      topics_to_explore: string[];
      problems_enjoyed: string[];
      hobbies: string[];
    };
    skills_and_strengths: {
      ratings: Record<string, number>;
      strength_tags: string[];
    };
    learning_preferences: string[];
    preferred_work_orientations: string[];
    curious_careers: string[];
    unsure_about_career: boolean;
    riasec_code: string;
    riasec_scores: Record<string, number>;
    riasec_source: string;
    completeness_ratio: number;
    missing_sections: string[];
  };
  section_b_ranked_educational_pathways: StreamRecommendation[];
  section_c_stream_suitability_scores: Array<{
    rank: number;
    pathway_id: string;
    code: string;
    pathway_name: string;
    category: string;
    suitability_score: number;
    match_category: string;
  }>;
  section_d_academic_readiness: Array<{
    pathway_id: string;
    pathway_name: string;
    academic_readiness: AcademicReadiness;
  }>;
  section_e_formal_admission_eligibility: Array<{
    pathway_id: string;
    pathway_name: string;
    formal_eligibility: FormalEligibility;
  }>;
  section_f_future_education_options: Array<
    FutureEducationOption & {
      via_pathway_id: string;
      via_pathway_name: string;
    }
  >;
  section_g_future_career_recommendations: FutureCareerRecommendation[];
  section_h_education_required_for_careers: EducationRequiredForCareer[];
  section_i_alternative_routes: {
    alternative_streams: Array<{
      pathway_id: string;
      pathway_name: string;
      suitability_score: number;
      match_category: string;
      why_it_matches: string;
      institutional_availability: string;
      verification_status: string;
    }>;
    additional_careers_from_top_pathway: Array<{
      title: string;
      slug: string;
      field?: string;
    }>;
  };
  section_j_suggested_next_steps: {
    recommended_next_education_step: string;
    subjects_to_focus_on: string[];
    skills_to_develop: string[];
    activities_to_explore: string[];
    admission_requirements_to_verify: string[];
  };
}

export class After10thApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'After10thApiError';
    this.status = status;
  }
}

async function handleApiResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body?.detail === 'string') {
        message = body.detail;
      } else if (Array.isArray(body?.detail) && body.detail.length > 0) {
        message = body.detail
          .map((d: { loc?: string[]; msg?: string }) =>
            d?.msg ? `${d.loc?.slice(1).join('.') || 'field'}: ${d.msg}` : JSON.stringify(d),
          )
          .join('; ');
      }
    } catch {
      // Keep status message if non-JSON error
    }
    throw new After10thApiError(message, res.status);
  }
  return (await res.json()) as T;
}

export async function validateAfter10thAssessment(
  payload: After10thAssessmentInput,
): Promise<AssessmentValidationResponse> {
  const res = await fetch(`${API_BASE}/api/after10th/assessment`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return handleApiResponse<AssessmentValidationResponse>(res);
}

export async function fetchAfter10thPathways(
  stateCode = 'KA',
  category?: PathwayCategory | string,
): Promise<PathwaysListResponse> {
  const params = new URLSearchParams({ state_code: stateCode });
  if (category) {
    params.set('category', category);
  }
  const res = await fetch(`${API_BASE}/api/after10th/pathways?${params.toString()}`);
  return handleApiResponse<PathwaysListResponse>(res);
}

export async function fetchAfter10thPathwayDetail(
  pathwayId: string,
  careerLimit = 20,
): Promise<PathwayDetailResponse> {
  const res = await fetch(
    `${API_BASE}/api/after10th/pathways/${encodeURIComponent(pathwayId)}?career_limit=${careerLimit}`,
  );
  return handleApiResponse<PathwayDetailResponse>(res);
}

export async function fetchStreamRecommendations(
  payload: After10thAssessmentInput,
  limit = 8,
  minSuitabilityThreshold = 0,
): Promise<StreamRecommendationResponse> {
  const res = await fetch(`${API_BASE}/api/after10th/stream-recommendations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ...payload,
      limit,
      min_suitability_threshold: minSuitabilityThreshold,
    }),
  });
  return handleApiResponse<StreamRecommendationResponse>(res);
}

export async function generateAfter10thGuidanceReport(
  payload: After10thAssessmentInput,
  options: {
    streamLimit?: number;
    careerLimit?: number;
    includeCareerEngine?: boolean;
  } = {},
): Promise<IntegratedGuidanceReport> {
  const res = await fetch(`${API_BASE}/api/after10th/guidance-report`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ...payload,
      stream_limit: options.streamLimit ?? 6,
      career_limit: options.careerLimit ?? 6,
      include_career_engine: options.includeCareerEngine ?? true,
    }),
  });
  return handleApiResponse<IntegratedGuidanceReport>(res);
}

export async function fetchCareerRoutesFrom10th(
  careerIdentifier: string,
  stateCode = 'KA',
  maxRoutes = 8,
): Promise<CareerRoutesResponse> {
  const params = new URLSearchParams({
    state_code: stateCode,
    max_routes: String(maxRoutes),
  });
  const res = await fetch(
    `${API_BASE}/api/after10th/career-routes/${encodeURIComponent(careerIdentifier)}?${params.toString()}`,
  );
  return handleApiResponse<CareerRoutesResponse>(res);
}

// ============================================================================
// STUDENT ASSESSMENT FORM HELPERS & CLIENT VALIDATION
// ============================================================================

export function createEmptyAfter10thAssessment(): After10thAssessmentInput {
  return {
    state_code: 'KA',
    board: 'Karnataka SSLC (KSEAB)',
    medium_of_instruction: 'English',
    subject_marks: {},
    aggregate_percentage: null,
    favourite_subjects: [],
    challenging_subjects: [],
    interests: { activities: [], topics: [], problems: [], hobbies: [] },
    activities: [],
    topics_to_explore: [],
    problems_enjoyed: [],
    hobbies: [],
    skills_and_strengths: {},
    strengths: [],
    learning_preferences: [],
    aspirations: null,
    curious_careers: [],
    work_activities_enjoyed: [],
    preferred_work_orientations: [],
    unsure_about_career: false,
    riasec_scores: null,
  };
}

export function validateAfter10thFormValues(
  input: After10thAssessmentInput,
): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  if (!input.state_code || input.state_code.trim().length < 2) {
    errors.push('Please select your state (currently KA — Karnataka is supported).');
  }
  if (!input.board || !input.board.trim()) {
    errors.push('Please select your 10th education board.');
  }

  for (const [subj, mark] of Object.entries(input.subject_marks || {})) {
    if (typeof mark !== 'number' || Number.isNaN(mark) || mark < 0 || mark > 100) {
      errors.push(`Mark for "${subj}" must be between 0 and 100.`);
    }
  }

  if (
    input.aggregate_percentage !== null &&
    input.aggregate_percentage !== undefined &&
    (Number.isNaN(input.aggregate_percentage) ||
      input.aggregate_percentage < 0 ||
      input.aggregate_percentage > 100)
  ) {
    errors.push('Aggregate percentage must be between 0 and 100.');
  }

  return { valid: errors.length === 0, errors };
}

export function computeLocalDraftCompleteness(input: After10thAssessmentInput): {
  completedCount: number;
  totalCount: number;
  percentage: number;
  missingLabels: string[];
} {
  const hasMarks =
    Object.keys(input.subject_marks || {}).length > 0 ||
    (input.aggregate_percentage !== null && input.aggregate_percentage !== undefined);
  const hasSubjPrefs =
    (input.favourite_subjects?.length ?? 0) > 0 || (input.challenging_subjects?.length ?? 0) > 0;
  const hasInterests =
    (input.activities?.length ?? 0) > 0 ||
    (input.topics_to_explore?.length ?? 0) > 0 ||
    (input.problems_enjoyed?.length ?? 0) > 0 ||
    (input.hobbies?.length ?? 0) > 0;
  const skillRatingCount =
    typeof input.skills_and_strengths === 'object' && !Array.isArray(input.skills_and_strengths)
      ? Object.keys(input.skills_and_strengths).length
      : 0;
  const hasSkills = skillRatingCount > 0 || (input.strengths?.length ?? 0) > 0;
  const hasLearning =
    (input.learning_preferences?.length ?? 0) > 0 ||
    (input.preferred_work_orientations?.length ?? 0) > 0;
  const hasAspirations =
    (input.curious_careers?.length ?? 0) > 0 || Boolean(input.unsure_about_career);

  const checks = [
    { ok: hasMarks, label: '10th Subject Marks' },
    { ok: hasSubjPrefs, label: 'Favourite / Challenging Subjects' },
    { ok: hasInterests, label: 'Interests & Activities' },
    { ok: hasSkills, label: 'Skills & Strengths (25% suitability weight)' },
    { ok: hasLearning, label: 'Learning Preferences' },
    { ok: hasAspirations, label: 'Career Idea or "Not Sure Yet"' },
  ];

  const completedCount = checks.filter((c) => c.ok).length;
  return {
    completedCount,
    totalCount: checks.length,
    percentage: Math.round((completedCount / checks.length) * 100),
    missingLabels: checks.filter((c) => !c.ok).map((c) => c.label),
  };
}

export const CATEGORY_LABELS: Record<string, string> = {
  puc_science: 'PUC Science',
  puc_commerce: 'PUC Commerce',
  puc_arts: 'PUC Arts / Humanities',
  polytechnic_diploma: 'Polytechnic Diploma',
  iti_vocational: 'ITI / Industrial Trade',
  vocational_nsqf: 'Vocational / NSQF',
  sports_education: 'Sports Education',
  other_recognized: 'Other Recognized',
};

export function formatVerificationLabel(status?: string): {
  label: string;
  variant: 'success' | 'warning' | 'neutral';
} {
  switch (status) {
    case 'verified_official':
      return { label: 'Verified Official Source', variant: 'success' };
    case 'partially_verified_institution_varies':
      return { label: 'Partially Verified (Check College)', variant: 'warning' };
    default:
      return { label: 'Verification Pending', variant: 'neutral' };
  }
}

export function formatEligibilityLabel(status?: string): {
  label: string;
  variant: 'success' | 'brand' | 'warning' | 'error' | 'neutral';
} {
  switch (status) {
    case 'eligible_now':
      return { label: 'Meets Base Criteria (Subject to Cutoffs)', variant: 'success' };
    case 'conditionally_eligible':
      return { label: 'Conditionally Eligible (Verify Rules)', variant: 'brand' };
    case 'requirements_to_verify':
      return { label: 'Verify Institution Rules', variant: 'warning' };
    case 'not_eligible':
      return { label: 'Below Minimum Marks Rule', variant: 'error' };
    default:
      return { label: 'Check Eligibility', variant: 'neutral' };
  }
}

const DRAFT_KEY = 'after10th_assessment_draft_v1';
const REPORT_KEY = 'after10th_latest_report_v1';

export function saveAfter10thDraft(draft: After10thAssessmentInput): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(DRAFT_KEY, JSON.stringify(draft));
  } catch {
    // ignore storage quota errors
  }
}

export function loadAfter10thDraft(): After10thAssessmentInput | null {
  if (typeof window === 'undefined') return null;
  try {
    const raw = localStorage.getItem(DRAFT_KEY);
    return raw ? (JSON.parse(raw) as After10thAssessmentInput) : null;
  } catch {
    return null;
  }
}

export function saveLatestAfter10thReport(report: IntegratedGuidanceReport): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(REPORT_KEY, JSON.stringify(report));
  } catch {
    // ignore storage quota errors
  }
}

export function loadLatestAfter10thReport(): IntegratedGuidanceReport | null {
  if (typeof window === 'undefined') return null;
  try {
    const raw = localStorage.getItem(REPORT_KEY);
    return raw ? (JSON.parse(raw) as IntegratedGuidanceReport) : null;
  } catch {
    return null;
  }
}

export function clearAfter10thStorage(): void {
  if (typeof window === 'undefined') return;
  localStorage.removeItem(DRAFT_KEY);
  localStorage.removeItem(REPORT_KEY);
}
