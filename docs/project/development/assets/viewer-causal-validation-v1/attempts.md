# Preserved adaptations and unsuccessful analysis assumptions

No measured process was discarded to obtain a favourable result.

- The first three prespecified ordinary pairs reproduced the loss. A fourth
  ordinary pair was an explicit cross-check after heavy probes became variable;
  its T process is much slower. All eight ordinary processes remain in the tables.
- Heavy probes and later independent minimal comparisons sometimes entered a
  slower CUDA-wait regime at almost unchanged present cadence. These are valid
  observations, not excluded outliers or claimed instrumentation-only failures.
  Their cause is not fully established. The protocol then switched to balanced
  within-process crossovers rather than resampling until independent means looked
  favourable. All earlier controls and negative results remain separate.
- The original analyser required steps200→600 everywhere. Heavy T run2 ended at
  step572 within its valid45s lifetime. The analyser assertion and its earlier
  partial summary are preserved as analyse-before-incomplete.py and
  summary-before-incomplete.json. The final common interval is200→500;200→600 is
  still reported wherever available and null otherwise. No raw data was changed.
- The prepared probe's cap computed sleep duration before releasing the observed
  snapshot, so cleanup could overshoot its minimum period. The minimal intervention
  measures remaining delay after the whole redraw callback and cleanup. Separate
  source archives/identities distinguish these implementations.
- prepare_lifetime.py and lifetime-sources.tar.gz were prepared but never built or
  measured independently. The within-process crossover superseded that plan.
- profile_cuda.py was prepared for static C/T traces but was not executed. The
  fixed-progress crossover rate/draw traces superseded it. No fictitious static
  profiling results are inferred from the script's existence.
- A redundant poll of an already completed local execution session returned an
  unknown-process error; it did not launch, alter or invalidate a measurement.

No CUDA scheduling, numerical or production implementation was changed. Diagnostic
particle suppression deliberately changes its image and is not a retention proposal.
