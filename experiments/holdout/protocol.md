# Fresh-function comparison

The question is whether the default wanna-split recommendation improves an
independent edit of a real function. The unit is one starting function.
Keep these results separate from the pilot used to develop the rubric.

- Select 20 top-level functions each from Rez developer packages and the
  CPython standard library before running the analyzer on either sample.
  Choose a range of substantial but locally testable tasks. Exclude the
  examples used to tune wanna-split and functions that require adding imports.
  These are purposive samples, so coverage applies to these samples only.
  Save each function verbatim with its origin. No inlining or rewriting.
- Freeze the analyzer, editor request, model settings and judge before
  measuring. Analyze all 40 functions. Report abstentions separately.
  Skip both model requests if the linter has no guidance to add.
- Use one plan in the default Review style. Run one independent Haiku
  session per arm in randomized order. Both receive the same source and
  request beginning with `revise this function for readability`. The
  guided prompt appends the actual wanna-split output. No retries for weak edits.
- Inspect generated modules before execution. Run both through the same
  checks against the original, including failure paths and observable
  effects where applicable. Require the entry point, parameter names,
  kinds and defaults, valid syntax and no added imports. Record failures
  by arm. Keep failed pairs out of the readability vote. A model or tool
  error is an incomplete measurement, never a win for the other arm.
- Sonnet sees the original and the two anonymous candidates with the
  frozen v2 rubric. Run two independent sessions in opposite orders.
  Retry an incomplete technical response once with unchanged settings
  and preserve the incomplete record. No retries on a valid vote.
- Overall preference is the primary result. Report following the caller
  and changing a rule separately. Each pair gets one outcome per question.
  Two votes for the same arm give it a win. Two explicit ties give a tie.
  Every other combination is a disagreement. Publish every outcome and
  both votes, including cases where the editor ignores the suggestion.
  Show the first available win and loss in sample order for visual review.
  If a category is absent, label any example from the pilot explicitly.

The test samples model preferences on these inputs. It cannot establish
that a person agrees with either judge vote. A passing set of scenarios
does not establish equivalence for every input.
