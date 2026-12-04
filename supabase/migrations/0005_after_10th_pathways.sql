-- ============================================================================
-- 0005_after_10th_pathways.sql
-- Normalized, multi-state expandable database schema for After-10th Stream
-- Recommendation, Education Pathway Mapping, and Career Guidance Reports.
--
-- Design Principles:
-- 1. Safe & idempotent: non-destructive to existing profiles, assessments,
--    career_goals, career_knowledge, and interest tables.
-- 2. Expandable: state_code ('KA' initially) allows onboarding additional
--    Indian states/boards later without schema changes.
-- 3. Separation of concerns: keeps O*NET career catalog separate from
--    education pathway records, connected via stable slug/SOC links.
-- 4. Multi-route support: supports multiple pathways to the same career.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. education_pathways: Top-level post-10th pathway categories
--    (PUC Science, PUC Commerce, PUC Arts, Polytechnic Diploma, ITI, Vocational, Sports)
-- ----------------------------------------------------------------------------
create table if not exists public.education_pathways (
  id                  text primary key,                         -- e.g. 'ka_puc_science', 'ka_polytechnic'
  state_code          text not null default 'KA',               -- ISO/state code for multi-state expansion
  state_name          text not null default 'Karnataka',
  category_code       text not null check (category_code in (
                        'puc_science', 'puc_commerce', 'puc_arts',
                        'polytechnic_diploma', 'iti_vocational',
                        'vocational_nsqf', 'sports_education', 'other_recognized'
                      )),
  name                text not null,
  short_name          text not null,
  governing_body      text not null,                            -- e.g. 'DPUE / KSEAB', 'DTE Karnataka', 'DITE / NCVT'
  entry_qualification text not null default '10th / SSLC Pass',
  mediums_supported   text[] not null default '{English}',
  description         text not null,
  official_portal_url text not null,
  verified_date       date not null default current_date,
  applicable_year     text not null default '2026-27',
  is_active           boolean not null default true,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now()
);

create index if not exists idx_edu_pathways_state_cat
  on public.education_pathways (state_code, category_code);

-- ----------------------------------------------------------------------------
-- 2. education_streams: Distinct sub-tracks under a pathway
--    (e.g., Engineering Diploma, Commercial & Design Diploma, CTS Engineering ITI)
-- ----------------------------------------------------------------------------
create table if not exists public.education_streams (
  id                  text primary key,
  pathway_id          text not null references public.education_pathways(id) on delete cascade,
  state_code          text not null default 'KA',
  stream_name         text not null,
  stream_type         text not null check (stream_type in (
                        'academic_puc', 'technical_diploma', 'non_engineering_diploma',
                        'iti_engineering', 'iti_non_engineering', 'nsqf_vocational',
                        'sports_integrated', 'open_schooling'
                      )),
  typical_duration    text not null,
  learning_style_tags text[] not null default '{}',
  core_aptitudes      text[] not null default '{}',
  description         text,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now()
);

create index if not exists idx_edu_streams_pathway
  on public.education_streams (pathway_id);

-- ----------------------------------------------------------------------------
-- 3. subject_combinations: Concrete combinations, diploma branches & ITI trades
--    (e.g., PCMB, PCMC, PCME, CEBA, SEBA, HEBA, HEPS, Diploma CSE, ITI Electrician)
-- ----------------------------------------------------------------------------
create table if not exists public.subject_combinations (
  id                        text primary key,                   -- e.g. 'ka_puc_sci_pcmb', 'ka_dip_cse'
  stream_id                 text not null references public.education_streams(id) on delete cascade,
  pathway_id                text not null references public.education_pathways(id) on delete cascade,
  state_code                text not null default 'KA',
  code                      text not null,                      -- e.g. 'PCMB', 'PCMC', 'CEBA', 'CSE', 'COPA'
  name                      text not null,
  subjects_or_modules       text[] not null default '{}',
  language_structure_note   text,                               -- e.g. '2 Languages (English compulsory + 1 MIL/Classical) + 4 Core Electives'
  duration_text             text not null,
  institutional_availability text not null check (institutional_availability in (
                              'widely_offered', 'select_institutions', 'specialized_or_womens_polytechnics',
                              'district_centers_merit_trials', 'varies_by_institution'
                            )),
  availability_note         text not null,
  official_source_url       text not null,
  verified_date             date not null default current_date,
  applicable_year           text not null default '2026-27',
  verification_status       text not null check (verification_status in (
                              'verified_official', 'partially_verified_institution_varies', 'needs_verification'
                            )),
  metadata                  jsonb not null default '{}'::jsonb,
  created_at                timestamptz not null default now(),
  updated_at                timestamptz not null default now()
);

create index if not exists idx_subj_comb_pathway
  on public.subject_combinations (pathway_id, stream_id);
create index if not exists idx_subj_comb_code
  on public.subject_combinations (state_code, code);

-- ----------------------------------------------------------------------------
-- 4. pathway_requirements: Formal admission eligibility & readiness rules
--    Kept separate from student suitability scores.
-- ----------------------------------------------------------------------------
create table if not exists public.pathway_requirements (
  id                       text primary key,
  combination_id           text references public.subject_combinations(id) on delete cascade,
  stream_id                text references public.education_streams(id) on delete cascade,
  state_code               text not null default 'KA',
  minimum_qualification    text not null,                       -- e.g. 'SSLC / Class 10 Pass'
  required_10th_subjects   text[] not null default '{}',        -- e.g. {'Mathematics', 'Science'}
  minimum_marks_percent    numeric(5,2),                        -- null when board pass only or cutoff varies by college
  marks_rule_note          text not null,
  age_requirement          text,                                -- e.g. 'Minimum 14 years as on Aug 1'
  selection_mode           text not null check (selection_mode in (
                             'board_pass_institutional_merit', 'state_merit_no_entrance',
                             'selection_trials_and_merit', 'entrance_exam', 'institution_specific'
                           )),
  domicile_or_quota_note   text,
  unverified_items         text[] not null default '{}',
  source_url               text not null,
  verified_date            date not null default current_date,
  applicable_year          text not null default '2026-27',
  verification_status      text not null check (verification_status in (
                             'verified_official', 'partially_verified_cutoff_varies', 'needs_verification'
                           )),
  created_at               timestamptz not null default now()
);

create index if not exists idx_pathway_req_comb
  on public.pathway_requirements (combination_id);

-- ----------------------------------------------------------------------------
-- 5. degree_programs: Higher education programs reachable after PUC/Diploma/ITI
-- ----------------------------------------------------------------------------
create table if not exists public.degree_programs (
  id                   text primary key,                        -- e.g. 'deg_be_btech_cse', 'deg_mbbs', 'deg_bcom'
  program_name         text not null,
  program_level        text not null check (program_level in (
                         'undergraduate', 'integrated_ug', 'postgraduate',
                         'advanced_diploma', 'diploma_lateral', 'certificate_equivalency'
                       )),
  duration_years       text not null,
  domain_family        text not null,
  typical_entrances    text[] not null default '{}',            -- e.g. {'KCET', 'COMEDK', 'JEE Main'}
  official_source_url  text,
  verified_date        date not null default current_date,
  applicable_year      text not null default '2026-27',
  created_at           timestamptz not null default now()
);

-- ----------------------------------------------------------------------------
-- 6. professional_qualifications: Statutory licenses, entrance exams & trade certs
-- ----------------------------------------------------------------------------
create table if not exists public.professional_qualifications (
  id                     text primary key,                      -- e.g. 'qual_ntc_ncvt', 'qual_nmc_mbbs', 'qual_dcet'
  name                   text not null,
  qualification_type     text not null check (qualification_type in (
                           'entrance_exam', 'statutory_license', 'national_trade_cert',
                           'coaching_diploma', 'professional_membership'
                         )),
  issuing_or_reg_body    text not null,                         -- e.g. 'KEA', 'DGT / NCVT', 'NMC', 'ICAI', 'BCI'
  statutory_act          text,                                  -- Real act if statutory (e.g. 'NMC Act, 2019')
  eligibility_summary    text not null,
  official_source_url    text,
  verified_date          date not null default current_date,
  applicable_year        text not null default '2026-27',
  created_at             timestamptz not null default now()
);

-- ----------------------------------------------------------------------------
-- 7. education_transitions: Multi-step directed education progression routes
--    Connects 10th -> Combination/Course -> Further Study -> Degree/Credential
-- ----------------------------------------------------------------------------
create table if not exists public.education_transitions (
  id                       text primary key,
  state_code               text not null default 'KA',
  from_stage_type          text not null check (from_stage_type in (
                             'class_10', 'subject_combination', 'diploma', 'iti', 'degree_program'
                           )),
  from_entity_id           text not null,                       -- e.g. 'sslc_10th' or 'ka_dip_cse'
  to_stage_type            text not null check (to_stage_type in (
                             'subject_combination', 'degree_program', 'professional_qualification', 'puc_equivalency'
                           )),
  to_entity_id             text not null,                       -- e.g. 'deg_be_btech_cse'
  transition_type          text not null check (transition_type in (
                             'direct_admission', 'merit_based_entry', 'entrance_exam_required',
                             'lateral_entry', 'language_equivalency', 'selection_trials'
                           )),
  required_condition       text not null,
  entrance_or_qual_id      text references public.professional_qualifications(id),
  source_url               text not null,
  verified_date            date not null default current_date,
  applicable_year          text not null default '2026-27',
  verification_status      text not null default 'verified_official',
  created_at               timestamptz not null default now()
);

create index if not exists idx_edu_trans_from
  on public.education_transitions (state_code, from_entity_id);
create index if not exists idx_edu_trans_to
  on public.education_transitions (state_code, to_entity_id);

-- ----------------------------------------------------------------------------
-- 8. career_education_links: Links O*NET careers to required degrees/qualifications
--    Keeps O*NET career data separated (references career_slug / soc_code only)
-- ----------------------------------------------------------------------------
create table if not exists public.career_education_links (
  id                       text primary key,
  onet_career_slug         text not null,                       -- References O*NET slug in onet_careers.json / career_knowledge
  onet_soc_code            text,
  career_family            text not null,
  degree_program_id        text references public.degree_programs(id) on delete cascade,
  qualification_id         text references public.professional_qualifications(id) on delete set null,
  route_priority           integer not null default 1,          -- 1 = primary/standard route, 2 = alternative route
  is_mandatory_statutory   boolean not null default false,
  route_notes              text not null,
  created_at               timestamptz not null default now()
);

create index if not exists idx_career_edu_links_slug
  on public.career_education_links (onet_career_slug);
create index if not exists idx_career_edu_links_family
  on public.career_education_links (career_family);

-- ----------------------------------------------------------------------------
-- 9. pathway_career_relationships: Direct & multi-hop links between 10th streams
--    and future career families / O*NET occupations
-- ----------------------------------------------------------------------------
create table if not exists public.pathway_career_relationships (
  id                  text primary key,
  combination_id      text not null references public.subject_combinations(id) on delete cascade,
  onet_career_slug    text,                                     -- Optional specific O*NET career link
  career_family       text not null,                            -- e.g. 'Technology & Computer Science', 'Healthcare & Medicine'
  route_type          text not null check (route_type in (
                        'primary_pathway', 'alternative_pathway', 'lateral_bridge_pathway', 'early_foundation'
                      )),
  typical_timeline    text not null,                            -- e.g. '2 yrs PUC + 4 yrs B.E./B.Tech'
  route_summary       text not null,
  requires_math       boolean not null default false,
  requires_biology    boolean not null default false,
  created_at          timestamptz not null default now()
);

create index if not exists idx_pcr_comb
  on public.pathway_career_relationships (combination_id);
create index if not exists idx_pcr_slug
  on public.pathway_career_relationships (onet_career_slug);

-- ----------------------------------------------------------------------------
-- 10. student_assessments: After-10th academic, interest, skill & aspiration intake
-- ----------------------------------------------------------------------------
create table if not exists public.student_assessments (
  id                      uuid primary key default gen_random_uuid(),
  user_id                 uuid not null references auth.users on delete cascade,
  state_code              text not null default 'KA',
  education_stage         text not null default 'sslc_10th',
  board                   text not null,                        -- e.g. 'Karnataka SSLC (KSEAB)', 'CBSE', 'ICSE'
  medium_of_instruction   text not null default 'English',
  subject_marks           jsonb not null default '{}'::jsonb,   -- e.g. {"Mathematics": 78, "Science": 82, ...}
  favourite_subjects      text[] not null default '{}',
  challenging_subjects    text[] not null default '{}',
  interests               jsonb not null default '{}'::jsonb,   -- activities, topics, problem types, hobbies
  skills_and_strengths    jsonb not null default '{}'::jsonb,   -- 7 core skill ratings / evidence
  aspirations             jsonb not null default '{}'::jsonb,   -- work orientation, curious careers, unsure flag
  riasec_scores           jsonb not null default '{}'::jsonb,
  created_at              timestamptz not null default now(),
  updated_at              timestamptz not null default now()
);

create index if not exists idx_student_assessments_user
  on public.student_assessments (user_id, created_at desc);

-- ----------------------------------------------------------------------------
-- 11. pathway_recommendations: Separate Engine 3 recommendation snapshots
--     Strictly separates personal suitability, academic readiness, and eligibility
-- ----------------------------------------------------------------------------
create table if not exists public.pathway_recommendations (
  id                           uuid primary key default gen_random_uuid(),
  assessment_id                uuid not null references public.student_assessments(id) on delete cascade,
  user_id                      uuid not null references auth.users on delete cascade,
  combination_id               text not null references public.subject_combinations(id) on delete cascade,
  rank_position                integer not null,
  personal_suitability_score   numeric(5,2) not null,           -- 0.00 - 100.00 (Interests, Skills, Subjects, Activities)
  academic_readiness_score     numeric(5,2) not null,           -- 0.00 - 100.00 (Marks / subject comfort alignment)
  formal_eligibility_status    text not null check (formal_eligibility_status in (
                                 'eligible_now', 'conditionally_eligible', 'requirements_to_verify', 'not_eligible'
                               )),
  match_category               text not null,                   -- 'Strong Fit' | 'Good Alternative Fit' | 'Exploratory Fit'
  score_breakdown              jsonb not null default '{}'::jsonb,
  explanation                  text not null,
  created_at                   timestamptz not null default now()
);

create index if not exists idx_pathway_recs_assessment
  on public.pathway_recommendations (assessment_id, rank_position);

-- ----------------------------------------------------------------------------
-- Row Level Security (RLS)
-- Reference catalog tables are publicly readable; student tables are strictly own-user.
-- ----------------------------------------------------------------------------
alter table public.education_pathways          enable row level security;
alter table public.education_streams           enable row level security;
alter table public.subject_combinations        enable row level security;
alter table public.pathway_requirements        enable row level security;
alter table public.degree_programs             enable row level security;
alter table public.professional_qualifications enable row level security;
alter table public.education_transitions       enable row level security;
alter table public.career_education_links      enable row level security;
alter table public.pathway_career_relationships enable row level security;
alter table public.student_assessments         enable row level security;
alter table public.pathway_recommendations     enable row level security;

-- Public read policies for reference tables
drop policy if exists "public read education_pathways" on public.education_pathways;
create policy "public read education_pathways" on public.education_pathways for select using (true);

drop policy if exists "public read education_streams" on public.education_streams;
create policy "public read education_streams" on public.education_streams for select using (true);

drop policy if exists "public read subject_combinations" on public.subject_combinations;
create policy "public read subject_combinations" on public.subject_combinations for select using (true);

drop policy if exists "public read pathway_requirements" on public.pathway_requirements;
create policy "public read pathway_requirements" on public.pathway_requirements for select using (true);

drop policy if exists "public read degree_programs" on public.degree_programs;
create policy "public read degree_programs" on public.degree_programs for select using (true);

drop policy if exists "public read professional_qualifications" on public.professional_qualifications;
create policy "public read professional_qualifications" on public.professional_qualifications for select using (true);

drop policy if exists "public read education_transitions" on public.education_transitions;
create policy "public read education_transitions" on public.education_transitions for select using (true);

drop policy if exists "public read career_education_links" on public.career_education_links;
create policy "public read career_education_links" on public.career_education_links for select using (true);

drop policy if exists "public read pathway_career_relationships" on public.pathway_career_relationships;
create policy "public read pathway_career_relationships" on public.pathway_career_relationships for select using (true);

-- User-isolated policies for student tables
drop policy if exists "own student_assessments" on public.student_assessments;
create policy "own student_assessments" on public.student_assessments
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "own pathway_recommendations" on public.pathway_recommendations;
create policy "own pathway_recommendations" on public.pathway_recommendations
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
