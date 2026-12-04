import test from 'node:test';
import assert from 'node:assert/strict';

import {
  After10thApiError,
  EDUCATION_LEVEL_MODULES,
  computeLocalDraftCompleteness,
  createEmptyAfter10thAssessment,
  fetchAfter10thPathways,
  formatEligibilityLabel,
  formatVerificationLabel,
  validateAfter10thAssessment,
  validateAfter10thFormValues,
} from '../src/lib/after10th.ts';

test('validateAfter10thFormValues catches invalid marks and accepts valid ranges', () => {
  const draft = createEmptyAfter10thAssessment();
  draft.subject_marks = { Mathematics: 105 };
  const bad = validateAfter10thFormValues(draft);
  assert.equal(bad.valid, false);
  assert.match(bad.errors[0], /between 0 and 100/i);

  draft.subject_marks = { Mathematics: 88, Science: 84 };
  const good = validateAfter10thFormValues(draft);
  assert.equal(good.valid, true);
  assert.equal(good.errors.length, 0);
});

test('computeLocalDraftCompleteness flags missing skills at 83% completeness', () => {
  const partial = createEmptyAfter10thAssessment();
  partial.subject_marks = { Mathematics: 88 };
  partial.favourite_subjects = ['Mathematics'];
  partial.topics_to_explore = ['Software & AI'];
  partial.learning_preferences = ['Hands-on labs'];
  partial.unsure_about_career = true;

  const res = computeLocalDraftCompleteness(partial);
  assert.equal(res.completedCount, 5);
  assert.equal(res.totalCount, 6);
  assert.equal(res.percentage, 83);
  assert.ok(res.missingLabels.some((m) => /Skills & Strengths/i.test(m)));

  partial.skills_and_strengths = { logical_thinking: 5 };
  const full = computeLocalDraftCompleteness(partial);
  assert.equal(full.percentage, 100);
  assert.equal(full.missingLabels.length, 0);
});

test('API client surfaces FastAPI HTTP errors cleanly and sends exact payload', async () => {
  const originalFetch = globalThis.fetch;
  try {
    let capturedUrl = '';
    let capturedMethod = '';
    globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
      capturedUrl = String(input);
      capturedMethod = init?.method || 'GET';
      return new Response(JSON.stringify({ detail: 'State MH pathways are not yet populated.' }), {
        status: 404,
        headers: { 'Content-Type': 'application/json' },
      });
    }) as typeof fetch;

    await assert.rejects(
      () => fetchAfter10thPathways('MH'),
      (err: unknown) => err instanceof After10thApiError && err.status === 404 && /State MH/.test(err.message),
    );
    assert.match(capturedUrl, /\/api\/after10th\/pathways\?state_code=MH/);
    assert.equal(capturedMethod, 'GET');

    globalThis.fetch = (async (_input: RequestInfo | URL, init?: RequestInit) => {
      assert.equal(init?.method, 'POST');
      return new Response(
        JSON.stringify({
          status: 'validated',
          persistence_mode: 'stateless',
          normalized_profile: {},
          evidence_coverage: {
            completeness_ratio: 0.83,
            aspirations_state: 'explicitly_unsure',
            missing_sections: ['skills_and_strengths'],
            missing_suitability_weight_pct: 25,
            warnings: ['Skills & strengths missing'],
            reliability_level: 'provisional',
            is_provisional: true,
            provisional_reason: 'Provisional due to missing skills',
          },
          onet_matcher_payload_preview: {},
          admission_disclaimer: 'Disclaimer',
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      );
    }) as typeof fetch;

    const draft = createEmptyAfter10thAssessment();
    draft.unsure_about_career = true;
    const out = await validateAfter10thAssessment(draft);
    assert.equal(out.evidence_coverage.is_provisional, true);
    assert.equal(out.evidence_coverage.reliability_level, 'provisional');
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('status formatters map eligibility and verification accurately without implying guaranteed admission', () => {
  const elig = formatEligibilityLabel('eligible_now');
  assert.equal(elig.variant, 'success');
  assert.match(elig.label, /Cutoffs|Criteria/i);
  assert.doesNotMatch(elig.label, /Guaranteed/i);
  assert.equal(formatEligibilityLabel('not_eligible').variant, 'error');
  assert.equal(formatEligibilityLabel('requirements_to_verify').variant, 'warning');
  assert.equal(formatVerificationLabel('verified_official').variant, 'success');
  assert.equal(formatVerificationLabel('partially_verified_institution_varies').variant, 'warning');
});

test('EDUCATION_LEVEL_MODULES enables 10th Completed and marks 12th/Degree/Masters Coming Soon', () => {
  const tenth = EDUCATION_LEVEL_MODULES.find((m) => m.id === '10th_completed');
  const others = EDUCATION_LEVEL_MODULES.filter((m) => m.id !== '10th_completed');
  assert.equal(tenth?.supported, true);
  assert.equal(others.length, 3);
  assert.ok(others.every((m) => m.supported === false && m.statusBadge === 'Coming Soon'));
});
