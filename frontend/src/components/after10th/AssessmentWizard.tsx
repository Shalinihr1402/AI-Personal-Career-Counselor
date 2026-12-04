import React, { useMemo, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  AlertTriangle,
  BookOpen,
  Check,
  CheckCircle2,
  Compass,
  GraduationCap,
  HelpCircle,
  Lightbulb,
  Plus,
  ShieldCheck,
  Sparkles,
  Trash2,
} from 'lucide-react';
import {
  type After10thAssessmentInput,
  type AssessmentValidationResponse,
  EDUCATION_LEVEL_MODULES,
  computeLocalDraftCompleteness,
  validateAfter10thAssessment,
  validateAfter10thFormValues,
} from '../../lib/after10th';
import { Button } from '../ui/Button';
import { Badge } from '../ui/Badge';
import { Card } from '../ui/Card';

interface AssessmentWizardProps {
  value: After10thAssessmentInput;
  onChange: (next: After10thAssessmentInput) => void;
  onSubmitReport: () => void;
  isSubmitting: boolean;
  submitError: string | null;
  initialStep?: number;
}

const STEPS = [
  { id: 0, title: 'Education Profile', subtitle: 'Board, state & medium', icon: GraduationCap },
  { id: 1, title: 'Marks & Subjects', subtitle: '10th scores & favourites', icon: BookOpen },
  { id: 2, title: 'Interests & Skills', subtitle: 'Activities, strengths & style', icon: Lightbulb },
  { id: 3, title: 'Career Idea', subtitle: 'Goals or "Not sure yet"', icon: Compass },
  { id: 4, title: 'Review & Generate', subtitle: 'Check completeness & run', icon: ShieldCheck },
];

const BOARDS = [
  'Karnataka SSLC (KSEAB)',
  'CBSE (Class 10)',
  'ICSE (Class 10)',
  'Other Recognized 10th Board',
];

const STATES = [
  { code: 'KA', label: 'Karnataka (Verified pathways available)' },
  { code: 'MH', label: 'Maharashtra (Coming soon)' },
  { code: 'TN', label: 'Tamil Nadu (Coming soon)' },
  { code: 'OTHER', label: 'Other Indian State (Coming soon)' },
];

const MEDIUMS = [
  { value: 'English', note: 'Fully supported right now' },
  { value: 'Kannada', note: 'Planned — will use verified English-medium catalogue' },
  { value: 'Hindi', note: 'Planned — will use verified English-medium catalogue' },
];

const COMMON_SUBJECTS = [
  'Mathematics',
  'Science',
  'Social Studies',
  'English',
  'Kannada',
  'Hindi',
  'Computer Applications',
  'Physical Education',
];

const ACTIVITY_OPTIONS = [
  'Coding or building small websites/apps',
  'Doing science experiments or learning how the body works',
  'Organizing events, managing money, or business ideas',
  'Drawing, sketching, photography, or design projects',
  'Playing competitive sports, athletics, or fitness training',
  'Fixing gadgets, circuits, machines, or hands-on crafts',
  'Helping classmates, volunteering, or explaining concepts',
  'Writing stories, debating, or reading about society & law',
];

const TOPIC_OPTIONS = [
  'Software & AI',
  'Medical & Biology',
  'Business & Accounting',
  'Engineering & Machines',
  'Design & Media',
  'Psychology & Helping People',
  'Sports & Physical Training',
  'Agriculture & Environment',
];

const SKILL_ITEMS = [
  { key: 'logical_thinking', label: 'Logical Thinking & Numbers', hint: 'Puzzles, math patterns, step-by-step reasoning' },
  { key: 'problem_solving', label: 'Problem Solving', hint: 'Finding ways around tricky questions or bugs' },
  { key: 'technical_ability', label: 'Technical / Hands-on Building', hint: 'Working with computers, tools, or circuits' },
  { key: 'creativity', label: 'Creativity & Visual Ideas', hint: 'Designing, drawing, storytelling, fresh ideas' },
  { key: 'communication', label: 'Communication & Explaining', hint: 'Speaking clearly, writing, helping others understand' },
  { key: 'leadership_teamwork', label: 'Teamwork & Organizing', hint: 'Leading group tasks or coordinating events' },
];

const STRENGTH_TAGS = [
  'Analytical mindset',
  'Hands-on practical worker',
  'Caring & patient helper',
  'Creative & visual thinker',
  'Persuasive & business-minded',
  'Disciplined & detail-oriented',
];

const LEARNING_PREFERENCES = [
  'Hands-on labs & building real projects',
  'Solving math, science, or logic problems',
  'Case studies, numbers & business discussions',
  'Reading, writing, debates & social topics',
  'Creative studio & visual exercises',
  'Outdoor practice, sports & workshop training',
];

const WORK_ORIENTATIONS = ['Technical', 'Scientific', 'Business', 'Creative', 'Social', 'Practical', 'Academic'];

const CAREER_IDEAS = [
  'Software Developer',
  'Data Analyst',
  'Doctor / Physician',
  'Chartered Accountant',
  'Mechanical Engineer',
  'Graphic Designer',
  'Psychologist',
  'Civil Engineer',
  'Teacher / Educator',
  'Electrician / Technician',
  'Sports Coach',
];

function toggleArrayItem(arr: string[], item: string): string[] {
  return arr.includes(item) ? arr.filter((x) => x !== item) : [...arr, item];
}

export const AssessmentWizard: React.FC<AssessmentWizardProps> = ({
  value,
  onChange,
  onSubmitReport,
  isSubmitting,
  submitError,
  initialStep = 0,
}) => {
  const [step, setStep] = useState(initialStep);
  const [newSubjectName, setNewSubjectName] = useState('');
  const [newCareerIdea, setNewCareerIdea] = useState('');
  const [newInterestText, setNewInterestText] = useState('');
  const [clientErrors, setClientErrors] = useState<string[]>([]);
  const [validationPreview, setValidationPreview] = useState<AssessmentValidationResponse | null>(null);
  const [validating, setValidating] = useState(false);

  const completeness = useMemo(() => computeLocalDraftCompleteness(value), [value]);

  const ratingsMap: Record<string, number> = useMemo(() => {
    if (typeof value.skills_and_strengths === 'object' && !Array.isArray(value.skills_and_strengths)) {
      const out: Record<string, number> = {};
      for (const [k, v] of Object.entries(value.skills_and_strengths)) {
        const num = Number(v);
        if (!Number.isNaN(num)) out[k] = num;
      }
      return out;
    }
    return {};
  }, [value.skills_and_strengths]);

  const computedAggregate = useMemo(() => {
    const vals = Object.values(value.subject_marks || {});
    if (vals.length === 0) return value.aggregate_percentage ?? null;
    const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
    return Math.round(avg * 100) / 100;
  }, [value.subject_marks, value.aggregate_percentage]);

  const updateField = <K extends keyof After10thAssessmentInput>(
    key: K,
    val: After10thAssessmentInput[K],
  ) => {
    onChange({ ...value, [key]: val });
    setValidationPreview(null);
  };

  const setSubjectMark = (subject: string, rawVal: string) => {
    const nextMarks = { ...(value.subject_marks || {}) };
    if (rawVal.trim() === '') {
      delete nextMarks[subject];
    } else {
      const parsed = Number(rawVal);
      nextMarks[subject] = Number.isNaN(parsed) ? 0 : parsed;
    }
    onChange({ ...value, subject_marks: nextMarks });
    setValidationPreview(null);
  };

  const addCustomSubject = () => {
    const clean = newSubjectName.trim();
    if (!clean) return;
    if (!(clean in value.subject_marks)) {
      setSubjectMark(clean, '75');
    }
    setNewSubjectName('');
  };

  const setSkillRating = (skillKey: string, rating: number) => {
    const nextRatings = { ...ratingsMap };
    if (nextRatings[skillKey] === rating) {
      delete nextRatings[skillKey];
    } else {
      nextRatings[skillKey] = rating;
    }
    updateField('skills_and_strengths', nextRatings);
  };

  const runServerValidation = async () => {
    const check = validateAfter10thFormValues(value);
    setClientErrors(check.errors);
    if (!check.valid) return;

    setValidating(true);
    try {
      const res = await validateAfter10thAssessment(value);
      setValidationPreview(res);
    } catch (err) {
      setClientErrors([err instanceof Error ? err.message : 'Unable to validate assessment with server.']);
    } finally {
      setValidating(false);
    }
  };

  const handleStepChange = (nextStep: number) => {
    const check = validateAfter10thFormValues(value);
    setClientErrors(check.errors);
    if (!check.valid && nextStep > step) return;
    setStep(nextStep);
    if (nextStep === 4) {
      void runServerValidation();
    }
  };

  const handleFinalSubmit = () => {
    const check = validateAfter10thFormValues(value);
    setClientErrors(check.errors);
    if (!check.valid) return;
    onSubmitReport();
  };

  return (
    <div className="space-y-6">
      {/* Friendly Progress & Completeness Header */}
      <Card padding="sm" className="border-[#C5E6E4] bg-gradient-to-r from-[#FFFFFF] to-[#F5FAF9]">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-xl bg-[#142B4A] text-white flex items-center justify-center shrink-0">
              <Sparkles className="w-5 h-5 text-[#2ED1CE]" />
            </div>
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h2 className="text-base sm:text-lg font-extrabold text-[#172638]">
                  Student Assessment
                </h2>
                <Badge variant={completeness.percentage === 100 ? 'success' : 'warning'} size="xs">
                  {completeness.percentage}% Evidence Complete ({completeness.completedCount}/{completeness.totalCount})
                </Badge>
              </div>
              <p className="text-xs sm:text-sm text-[#64748B] mt-0.5">
                Answer step by step at your own pace. You do not need to know a final career yet.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1.5 w-full lg:w-64" aria-label="Assessment steps">
            {STEPS.map((s) => (
              <button
                key={s.id}
                type="button"
                onClick={() => handleStepChange(s.id)}
                title={s.title}
                aria-label={`Step ${s.id + 1}: ${s.title}`}
                className={`h-2.5 flex-1 rounded-full transition-all cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                  s.id === step
                    ? 'bg-[#142B4A]'
                    : s.id < step
                      ? 'bg-[#168C89]'
                      : 'bg-[#E2E8F0]'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Interactive Step Pills */}
        <nav className="grid grid-cols-2 sm:grid-cols-5 gap-2 mt-4 pt-4 border-t border-[#E2E8F0]" aria-label="Form sections">
          {STEPS.map((s) => {
            const Icon = s.icon;
            const active = s.id === step;
            return (
              <button
                key={s.id}
                type="button"
                onClick={() => handleStepChange(s.id)}
                className={`flex items-center gap-2 p-2.5 rounded-xl border text-left transition-all cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                  active
                    ? 'bg-[#142B4A] text-white border-[#142B4A] shadow-xs'
                    : 'bg-white text-[#172638] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                }`}
              >
                <Icon className={`w-4 h-4 shrink-0 ${active ? 'text-[#2ED1CE]' : 'text-[#168C89]'}`} />
                <div className="min-w-0">
                  <span className="text-xs font-bold block truncate">{s.id + 1}. {s.title}</span>
                  <span className={`text-[10px] block truncate ${active ? 'text-slate-300' : 'text-[#64748B]'}`}>
                    {s.subtitle}
                  </span>
                </div>
              </button>
            );
          })}
        </nav>
      </Card>

      {clientErrors.length > 0 && (
        <div
          role="alert"
          className="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-900 flex items-start gap-3"
        >
          <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Please fix these input issues before continuing:</p>
            <ul className="list-disc pl-5 mt-1 space-y-0.5 text-xs">
              {clientErrors.map((err) => (
                <li key={err}>{err}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Main Step Card */}
      <Card padding="lg">
        {/* STEP 1: ONBOARDING & EDUCATION PROFILE */}
        {step === 0 && (
          <div className="space-y-6">
            <div>
              <Badge variant="brand" size="xs">Step 1 • Onboarding &amp; Education Level</Badge>
              <h3 className="text-xl font-extrabold text-[#172638] mt-2">
                Select your current stage of education
              </h3>
              <p className="text-sm text-[#64748B] mt-1">
                Choose the education level you have completed so we load the right assessment and pathway guidance module.
              </p>
            </div>

            {/* Modular Future-Ready Education Level Selector */}
            <div>
              <span className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                Current Education Level
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3" role="radiogroup" aria-label="Select education level">
                {EDUCATION_LEVEL_MODULES.map((lvl) => {
                  const isActive = lvl.id === '10th_completed';
                  return (
                    <button
                      key={lvl.id}
                      type="button"
                      disabled={!lvl.supported}
                      aria-checked={isActive}
                      role="radio"
                      className={`p-3.5 rounded-xl border text-left transition-all flex flex-col justify-between gap-2 ${
                        isActive
                          ? 'bg-[#EAF5F4] border-[#168C89] ring-1 ring-[#168C89] cursor-pointer'
                          : 'bg-[#F8FAFC] border-[#E2E8F0] opacity-65 cursor-not-allowed'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2 w-full">
                        <span className="text-sm font-extrabold text-[#172638]">{lvl.label}</span>
                        <Badge variant={lvl.supported ? 'success' : 'neutral'} size="xs">
                          {lvl.statusBadge}
                        </Badge>
                      </div>
                      <span className="text-[11px] text-[#64748B] leading-snug">{lvl.subtitle}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="bg-[#EAF5F4]/60 border border-[#C5E6E4] rounded-2xl p-4 flex items-start gap-3 text-xs sm:text-sm text-[#172638]">
              <HelpCircle className="w-5 h-5 text-[#168C89] shrink-0 mt-0.5" />
              <div>
                <p className="font-bold">Three separate checks — so you are never judged unfairly:</p>
                <p className="text-[#334155] mt-1 leading-relaxed">
                  <strong>1. Personal Fit</strong> (interests, skills, favourite subjects, learning style) ·{' '}
                  <strong>2. Academic Readiness</strong> (subject marks) ·{' '}
                  <strong>3. Official Admission Rules</strong> (what Karnataka institutions require). Low marks never shrink your personal interest score!
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label htmlFor="after10th-state" className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                  State Education System
                </label>
                <select
                  id="after10th-state"
                  value={value.state_code}
                  onChange={(e) => updateField('state_code', e.target.value)}
                  className="w-full rounded-xl border border-[#E2E8F0] bg-white px-3.5 py-2.5 text-sm font-medium text-[#172638] focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                >
                  {STATES.map((s) => (
                    <option key={s.code} value={s.code}>{s.label}</option>
                  ))}
                </select>
                {value.state_code !== 'KA' && (
                  <p className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-xl px-3 py-2 mt-2">
                    Only Karnataka (KA) verified pathways are active right now; other states will return a helpful notice instead of guessing rules.
                  </p>
                )}
              </div>

              <div>
                <label htmlFor="after10th-board" className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                  10th Standard Education Board
                </label>
                <select
                  id="after10th-board"
                  value={value.board}
                  onChange={(e) => updateField('board', e.target.value)}
                  className="w-full rounded-xl border border-[#E2E8F0] bg-white px-3.5 py-2.5 text-sm font-medium text-[#172638] focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                >
                  {BOARDS.map((b) => (
                    <option key={b} value={b}>{b}</option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <span className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                Medium of Instruction
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {MEDIUMS.map((m) => {
                  const selected = value.medium_of_instruction === m.value;
                  return (
                    <button
                      key={m.value}
                      type="button"
                      onClick={() => updateField('medium_of_instruction', m.value)}
                      className={`p-3.5 rounded-xl border text-left transition-all cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                        selected
                          ? 'bg-[#EAF5F4] border-[#168C89] ring-1 ring-[#168C89]'
                          : 'bg-white border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold text-[#172638]">{m.value}</span>
                        {selected && <CheckCircle2 className="w-4 h-4 text-[#168C89]" />}
                      </div>
                      <span className="text-xs text-[#64748B] mt-1 block">{m.note}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* STEP 2: MARKS & SUBJECTS */}
        {step === 1 && (
          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <Badge variant="brand" size="xs">Step 2 • Subject Marks &amp; Preferences</Badge>
                <h3 className="text-xl font-extrabold text-[#172638] mt-2">
                  Your 10th Marks, Favourite Subjects &amp; Tough Ones
                </h3>
                <p className="text-sm text-[#64748B] mt-1">
                  Enter latest exam or pre-board marks (0–100%). Leave any unattempted subject blank.
                </p>
              </div>
              {computedAggregate !== null && (
                <div className="rounded-xl bg-[#142B4A] text-white px-4 py-2.5 text-center shrink-0">
                  <span className="text-[10px] uppercase tracking-wider text-slate-300 block font-bold">
                    Calculated Average
                  </span>
                  <span className="text-xl font-extrabold">{computedAggregate}%</span>
                </div>
              )}
            </div>

            {/* Quick Subject Marks Table */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {Array.from(new Set([...COMMON_SUBJECTS, ...Object.keys(value.subject_marks || {})])).map((subj) => {
                const rawVal = value.subject_marks?.[subj];
                return (
                  <div key={subj} className="rounded-xl border border-[#E2E8F0] p-3 bg-[#F8FAFC]">
                    <div className="flex items-center justify-between mb-1.5">
                      <label htmlFor={`mark-${subj}`} className="text-xs font-bold text-[#172638]">
                        {subj}
                      </label>
                      {rawVal !== undefined && (
                        <button
                          type="button"
                          onClick={() => setSubjectMark(subj, '')}
                          aria-label={`Clear ${subj} mark`}
                          className="text-slate-400 hover:text-rose-600 cursor-pointer"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      <input
                        id={`mark-${subj}`}
                        type="number"
                        min={0}
                        max={100}
                        placeholder="e.g. 78"
                        value={rawVal ?? ''}
                        onChange={(e) => setSubjectMark(subj, e.target.value)}
                        className="w-full rounded-lg border border-[#E2E8F0] bg-white px-2.5 py-1.5 text-sm font-semibold text-[#172638] focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                      />
                      <span className="text-xs text-[#64748B] font-semibold">%</span>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <input
                type="text"
                value={newSubjectName}
                onChange={(e) => setNewSubjectName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addCustomSubject())}
                placeholder="Add another subject (e.g. Sanskrit, Accountancy)"
                className="flex-1 min-w-[220px] rounded-xl border border-[#E2E8F0] px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#168C89]"
              />
              <Button type="button" variant="secondary" size="sm" leftIcon={<Plus className="w-3.5 h-3.5" />} onClick={addCustomSubject}>
                Add Subject
              </Button>
            </div>

            {/* Favourite Subjects */}
            <div>
              <span className="block text-xs font-bold uppercase tracking-wider text-[#172638] mb-2">
                Which subjects do you genuinely enjoy? (20% of Personal Fit score)
              </span>
              <div className="flex flex-wrap gap-2">
                {COMMON_SUBJECTS.map((subj) => {
                  const active = value.favourite_subjects.includes(subj);
                  return (
                    <button
                      key={`fav-${subj}`}
                      type="button"
                      onClick={() => updateField('favourite_subjects', toggleArrayItem(value.favourite_subjects, subj))}
                      className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition-all cursor-pointer flex items-center gap-1.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                        active
                          ? 'bg-[#168C89] text-white border-[#168C89]'
                          : 'bg-white text-[#172638] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {active && <Check className="w-3.5 h-3.5" />}
                      <span>{subj}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Challenging Subjects */}
            <div>
              <span className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                Any subjects you find tough or stressful? (Optional)
              </span>
              <div className="flex flex-wrap gap-2">
                {COMMON_SUBJECTS.map((subj) => {
                  const active = value.challenging_subjects.includes(subj);
                  return (
                    <button
                      key={`chal-${subj}`}
                      type="button"
                      onClick={() => updateField('challenging_subjects', toggleArrayItem(value.challenging_subjects, subj))}
                      className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition-all cursor-pointer flex items-center gap-1.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                        active
                          ? 'bg-amber-100 text-amber-900 border-amber-300'
                          : 'bg-white text-[#64748B] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {active && <Check className="w-3.5 h-3.5" />}
                      <span>{subj}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* STEP 3: INTERESTS, SKILLS, STRENGTHS & LEARNING PREFERENCES */}
        {step === 2 && (
          <div className="space-y-6">
            <div>
              <Badge variant="brand" size="xs">Step 3 • Interests, Skills &amp; Learning Style</Badge>
              <h3 className="text-xl font-extrabold text-[#172638] mt-2">
                What do you enjoy doing, and where are your strengths?
              </h3>
              <p className="text-sm text-[#64748B] mt-1">
                Interests (30%), Skills &amp; Strengths (25%), and Learning Style (15%) make up 70% of your stream suitability score.
              </p>
            </div>

            {/* Activities & Topics */}
            <div className="space-y-3">
              <span className="block text-xs font-bold uppercase tracking-wider text-[#172638]">
                Activities &amp; Projects You Enjoy
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {ACTIVITY_OPTIONS.map((act) => {
                  const active = value.activities.includes(act);
                  return (
                    <button
                      key={act}
                      type="button"
                      onClick={() => updateField('activities', toggleArrayItem(value.activities, act))}
                      className={`p-3 rounded-xl border text-left text-xs sm:text-sm font-medium transition-all cursor-pointer flex items-start gap-2.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                        active
                          ? 'bg-[#EAF5F4] border-[#168C89] text-[#142B4A] font-semibold'
                          : 'bg-white border-[#E2E8F0] text-[#334155] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      <span className={`w-4 h-4 rounded border flex items-center justify-center shrink-0 mt-0.5 ${active ? 'bg-[#168C89] border-[#168C89] text-white' : 'border-slate-300'}`}>
                        {active && <Check className="w-3 h-3" />}
                      </span>
                      <span>{act}</span>
                    </button>
                  );
                })}
              </div>

              <span className="block text-xs font-bold uppercase tracking-wider text-[#172638] pt-2">
                Topics You Want to Explore
              </span>
              <div className="flex flex-wrap gap-2">
                {TOPIC_OPTIONS.map((topic) => {
                  const active = value.topics_to_explore.includes(topic);
                  return (
                    <button
                      key={topic}
                      type="button"
                      onClick={() => updateField('topics_to_explore', toggleArrayItem(value.topics_to_explore, topic))}
                      className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition-all cursor-pointer ${
                        active
                          ? 'bg-[#142B4A] text-white border-[#142B4A]'
                          : 'bg-white text-[#172638] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {topic}
                    </button>
                  );
                })}
              </div>

              <div className="flex flex-wrap items-center gap-2 pt-1">
                <input
                  type="text"
                  value={newInterestText}
                  onChange={(e) => setNewInterestText(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && newInterestText.trim()) {
                      e.preventDefault();
                      updateField('topics_to_explore', toggleArrayItem(value.topics_to_explore, newInterestText.trim()));
                      setNewInterestText('');
                    }
                  }}
                  placeholder="Add your own interest or hobby (e.g. Robotics, Music, Cricket)"
                  className="flex-1 min-w-[240px] rounded-xl border border-[#E2E8F0] px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                />
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    if (!newInterestText.trim()) return;
                    updateField('topics_to_explore', toggleArrayItem(value.topics_to_explore, newInterestText.trim()));
                    setNewInterestText('');
                  }}
                >
                  Add Interest
                </Button>
              </div>
            </div>

            {/* Skills Rating (1-5) */}
            <div className="pt-2 border-t border-[#E2E8F0]">
              <div className="flex items-center justify-between flex-wrap gap-2 mb-3">
                <span className="text-xs font-bold uppercase tracking-wider text-[#172638]">
                  Rate Your Comfort in Core Skills (1 = Beginner, 5 = Strong)
                </span>
                <Badge variant="neutral" size="xs">25% of Suitability Score</Badge>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {SKILL_ITEMS.map((skill) => {
                  const current = ratingsMap[skill.key] ?? 0;
                  return (
                    <div key={skill.key} className="rounded-xl border border-[#E2E8F0] p-3.5 bg-[#F8FAFC]">
                      <div className="flex items-start justify-between gap-2 mb-2">
                        <div>
                          <p className="text-sm font-bold text-[#172638]">{skill.label}</p>
                          <p className="text-xs text-[#64748B]">{skill.hint}</p>
                        </div>
                        {current > 0 && (
                          <Badge variant="brand" size="xs">{current}/5</Badge>
                        )}
                      </div>
                      <div className="flex items-center gap-1.5" role="group" aria-label={`Rate ${skill.label}`}>
                        {[1, 2, 3, 4, 5].map((num) => (
                          <button
                            key={num}
                            type="button"
                            onClick={() => setSkillRating(skill.key, num)}
                            className={`flex-1 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer ${
                              current === num
                                ? 'bg-[#168C89] text-white border-[#168C89]'
                                : 'bg-white text-[#64748B] border-[#E2E8F0] hover:border-[#168C89]'
                            }`}
                          >
                            {num}
                          </button>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>

              <span className="block text-xs font-bold uppercase tracking-wider text-[#64748B] mt-4 mb-2">
                Strength Tags (Pick any that feel like you)
              </span>
              <div className="flex flex-wrap gap-2">
                {STRENGTH_TAGS.map((tag) => {
                  const active = value.strengths.includes(tag);
                  return (
                    <button
                      key={tag}
                      type="button"
                      onClick={() => updateField('strengths', toggleArrayItem(value.strengths, tag))}
                      className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all cursor-pointer ${
                        active
                          ? 'bg-[#EAF5F4] text-[#168C89] border-[#168C89]'
                          : 'bg-white text-[#64748B] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {tag}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Learning Preferences & Work Orientations */}
            <div className="pt-2 border-t border-[#E2E8F0] space-y-3">
              <span className="block text-xs font-bold uppercase tracking-wider text-[#172638]">
                How Do You Learn Best? (15% of Suitability Score)
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {LEARNING_PREFERENCES.map((pref) => {
                  const active = value.learning_preferences.includes(pref);
                  return (
                    <button
                      key={pref}
                      type="button"
                      onClick={() => updateField('learning_preferences', toggleArrayItem(value.learning_preferences, pref))}
                      className={`p-3 rounded-xl border text-left text-xs sm:text-sm font-medium transition-all cursor-pointer flex items-center gap-2.5 ${
                        active
                          ? 'bg-[#EAF5F4] border-[#168C89] text-[#142B4A] font-semibold'
                          : 'bg-white border-[#E2E8F0] text-[#334155] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      <CheckCircle2 className={`w-4 h-4 shrink-0 ${active ? 'text-[#168C89]' : 'text-slate-300'}`} />
                      <span>{pref}</span>
                    </button>
                  );
                })}
              </div>

              <span className="block text-xs font-bold uppercase tracking-wider text-[#64748B] pt-2">
                Preferred Environment / Orientation
              </span>
              <div className="flex flex-wrap gap-2">
                {WORK_ORIENTATIONS.map((orient) => {
                  const active = value.preferred_work_orientations.includes(orient);
                  return (
                    <button
                      key={orient}
                      type="button"
                      onClick={() => updateField('preferred_work_orientations', toggleArrayItem(value.preferred_work_orientations, orient))}
                      className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition-all cursor-pointer ${
                        active
                          ? 'bg-[#142B4A] text-white border-[#142B4A]'
                          : 'bg-white text-[#64748B] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {orient}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* STEP 4: CAREER ASPIRATIONS & EXPLICIT "NOT SURE YET" */}
        {step === 3 && (
          <div className="space-y-6">
            <div>
              <Badge variant="brand" size="xs">Step 4 • Career Curiosity</Badge>
              <h3 className="text-xl font-extrabold text-[#172638] mt-2">
                Do you already have any future careers in mind?
              </h3>
              <p className="text-sm text-[#64748B] mt-1">
                It is completely normal not to have one final career picked yet. Tell us openly below!
              </p>
            </div>

            {/* Prominent "Not sure yet" explicit selector */}
            <button
              type="button"
              onClick={() =>
                onChange({
                  ...value,
                  unsure_about_career: !value.unsure_about_career,
                  curious_careers: !value.unsure_about_career ? [] : value.curious_careers,
                })
              }
              className={`w-full p-5 rounded-2xl border-2 text-left transition-all cursor-pointer flex items-start gap-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89] ${
                value.unsure_about_career
                  ? 'bg-[#EAF5F4] border-[#168C89] shadow-xs'
                  : 'bg-white border-[#E2E8F0] hover:border-[#168C89]/50'
              }`}
            >
              <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center shrink-0 mt-0.5 ${value.unsure_about_career ? 'bg-[#168C89] border-[#168C89] text-white' : 'border-slate-300'}`}>
                {value.unsure_about_career && <Check className="w-4 h-4" />}
              </div>
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-base font-extrabold text-[#172638]">
                    Not sure yet — help me discover streams &amp; careers
                  </span>
                  <Badge variant="brand" size="xs">Keeps All Pathways Open</Badge>
                </div>
                <p className="text-xs sm:text-sm text-[#475569] mt-1">
                  Selecting this tells the recommendation engine you are exploring openly (uses balanced neutral weighting instead of penalizing you for not guessing a job title).
                </p>
              </div>
            </button>

            <div className={value.unsure_about_career ? 'opacity-50 pointer-events-none' : ''}>
              <span className="block text-xs font-bold uppercase tracking-wider text-[#172638] mb-2">
                Or pick 1–3 career ideas you are curious about:
              </span>
              <div className="flex flex-wrap gap-2 mb-3">
                {CAREER_IDEAS.map((career) => {
                  const active = value.curious_careers.includes(career);
                  return (
                    <button
                      key={career}
                      type="button"
                      onClick={() =>
                        onChange({
                          ...value,
                          unsure_about_career: false,
                          curious_careers: toggleArrayItem(value.curious_careers, career),
                        })
                      }
                      className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition-all cursor-pointer ${
                        active
                          ? 'bg-[#142B4A] text-white border-[#142B4A]'
                          : 'bg-white text-[#172638] border-[#E2E8F0] hover:bg-[#F8FAFC]'
                      }`}
                    >
                      {career}
                    </button>
                  );
                })}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <input
                  type="text"
                  value={newCareerIdea}
                  onChange={(e) => setNewCareerIdea(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && newCareerIdea.trim()) {
                      e.preventDefault();
                      onChange({
                        ...value,
                        unsure_about_career: false,
                        curious_careers: toggleArrayItem(value.curious_careers, newCareerIdea.trim()),
                      });
                      setNewCareerIdea('');
                    }
                  }}
                  placeholder="Type any career you are curious about..."
                  className="flex-1 min-w-[220px] rounded-xl border border-[#E2E8F0] px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#168C89]"
                />
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    if (!newCareerIdea.trim()) return;
                    onChange({
                      ...value,
                      unsure_about_career: false,
                      curious_careers: toggleArrayItem(value.curious_careers, newCareerIdea.trim()),
                    });
                    setNewCareerIdea('');
                  }}
                >
                  Add Career Idea
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* STEP 5: REVIEW & SUBMIT */}
        {step === 4 && (
          <div className="space-y-6">
            <div>
              <Badge variant="brand" size="xs">Step 5 • Review &amp; Submit</Badge>
              <h3 className="text-xl font-extrabold text-[#172638] mt-2">
                Review Your Profile Before Generating Guidance
              </h3>
              <p className="text-sm text-[#64748B] mt-1">
                We run a quick evidence check so you know whether your recommendation report will be Complete or Provisional.
              </p>
            </div>

            {/* Live Validation & Provisional Preview */}
            {validating && (
              <div className="rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] p-4 text-sm text-[#475569]">
                Checking assessment evidence coverage with backend API...
              </div>
            )}

            {validationPreview && (
              <div
                className={`rounded-2xl border p-4 sm:p-5 ${
                  validationPreview.evidence_coverage.is_provisional
                    ? 'bg-amber-50 border-amber-200 text-amber-950'
                    : 'bg-emerald-50 border-emerald-200 text-emerald-950'
                }`}
              >
                <div className="flex items-start justify-between gap-3 flex-wrap">
                  <div className="flex items-start gap-2.5">
                    {validationPreview.evidence_coverage.is_provisional ? (
                      <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                    ) : (
                      <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
                    )}
                    <div>
                      <p className="font-extrabold text-sm sm:text-base">
                        {validationPreview.evidence_coverage.is_provisional
                          ? `Provisional Preview (${Math.round(validationPreview.evidence_coverage.completeness_ratio * 100)}% Complete)`
                          : '100% Complete Evidence — Ready for Full Guidance Report'}
                      </p>
                      <p className="text-xs sm:text-sm mt-1">
                        {validationPreview.evidence_coverage.provisional_reason ||
                          'All 6 assessment sections provided. Your stream suitability, academic readiness, and eligibility can all be evaluated reliably.'}
                      </p>
                    </div>
                  </div>
                  <Badge variant={validationPreview.evidence_coverage.is_provisional ? 'warning' : 'success'} size="sm">
                    {validationPreview.evidence_coverage.reliability_level.toUpperCase()}
                  </Badge>
                </div>

                {validationPreview.evidence_coverage.warnings.length > 0 && (
                  <ul className="mt-3 pl-7 list-disc text-xs space-y-1">
                    {validationPreview.evidence_coverage.warnings.map((w) => (
                      <li key={w}>{w}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {/* Summary Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="rounded-xl border border-[#E2E8F0] p-4 bg-[#F8FAFC] space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#172638]">Education &amp; Marks</span>
                  <button type="button" onClick={() => setStep(1)} className="text-xs font-bold text-[#168C89] hover:underline cursor-pointer">
                    Edit
                  </button>
                </div>
                <p className="text-xs text-[#475569]">Board: {value.board} · Medium: {value.medium_of_instruction}</p>
                <p className="text-xs text-[#475569]">
                  Subjects entered: {Object.keys(value.subject_marks).length || 'None yet'}
                  {computedAggregate !== null ? ` (Avg ${computedAggregate}%)` : ''}
                </p>
                <p className="text-xs text-[#475569]">
                  Favourite: {value.favourite_subjects.join(', ') || 'None selected'}
                </p>
              </div>

              <div className="rounded-xl border border-[#E2E8F0] p-4 bg-[#F8FAFC] space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#172638]">Interests, Skills &amp; Career Idea</span>
                  <button type="button" onClick={() => setStep(2)} className="text-xs font-bold text-[#168C89] hover:underline cursor-pointer">
                    Edit
                  </button>
                </div>
                <p className="text-xs text-[#475569]">
                  Interests &amp; Topics: {value.activities.length + value.topics_to_explore.length} selected
                </p>
                <p className="text-xs text-[#475569]">
                  Skills rated: {Object.keys(ratingsMap).length} · Strength tags: {value.strengths.length}
                </p>
                <p className="text-xs text-[#475569]">
                  Career goal:{' '}
                  {value.unsure_about_career
                    ? 'Not sure yet (Neutral exploration)'
                    : value.curious_careers.join(', ') || 'Not answered yet'}
                </p>
              </div>
            </div>

            {completeness.missingLabels.length > 0 && (
              <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3.5 text-xs text-amber-900">
                <span className="font-bold">Missing sections: </span>
                {completeness.missingLabels.join(' · ')}. You can still submit now to preview a provisional report, or jump back to fill them in.
              </div>
            )}

            {submitError && (
              <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800 flex items-start gap-2.5">
                <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
                <div>
                  <p className="font-bold">Could not generate guidance report</p>
                  <p className="text-xs mt-0.5">{submitError}</p>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Footer Step Controls */}
        <div className="mt-8 pt-6 border-t border-[#E2E8F0] flex flex-wrap items-center justify-between gap-3">
          <Button
            type="button"
            variant="outline"
            onClick={() => handleStepChange(Math.max(0, step - 1))}
            disabled={step === 0 || isSubmitting}
            leftIcon={<ArrowLeft className="w-4 h-4" />}
          >
            Previous Step
          </Button>

          {step < STEPS.length - 1 ? (
            <Button
              type="button"
              variant="primary"
              onClick={() => handleStepChange(step + 1)}
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              Next: {STEPS[step + 1].title}
            </Button>
          ) : (
            <Button
              type="button"
              variant="teal"
              size="lg"
              isLoading={isSubmitting}
              onClick={handleFinalSubmit}
              rightIcon={<Sparkles className="w-4 h-4" />}
            >
              {isSubmitting ? 'Analyzing Streams & Careers...' : 'Generate Personalized Guidance Report'}
            </Button>
          )}
        </div>
      </Card>
    </div>
  );
};

export default AssessmentWizard;
