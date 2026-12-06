# Fill scheduling equivalence argument

The rejected experimental change is the owner-index expression in `native/solver.cu`, after
`lane >= count` returns and after the immutable compact-grid build-failure gate.
Only operation 12, compact-grid input, and counts at least 262,144 select identity
order. Operation 4, smaller input, sorted fallback, numerical stages and entry
points retain their previous owner mapping. No ABI/layout/launch changes occur.

For admitted grids, grouped indices are a permutation of `[0,N)`. Replacing this
permutation with `i=lane` still assigns exactly one lane to each complete row.
Positions, cell offsets, grouped indices, row offsets and tile offsets are read-only
for the entire fill. Each owner executes the same cell traversal, strict distance
predicate and self exclusion. Every store belongs to its own row. In tiled layout,
`tile_base + column*32 + owner%32` is disjoint for different owners; CSR intervals
are disjoint by the completed checked prefix. No floating-point reduction changes.

Fill order inside a row was already spatial, rather than identity ordered. The
unchanged operation 18 sorts the entire completed row before PBF arithmetic.
Thus the same ascending identities enter all density/lambda/correction reductions.
No row truncation, cap, precision, support, projection or effects policy changes.

Invalid row offsets still fail before any store. `errors[i]` remains owner-indexed;
atomic minimum diagnostic selection still packs identity in the high word and the
first expression error in the low word. The completed fill/sort observation boundary
and Rust cancellation polls are unchanged. A rejected fill cannot write accepted
host particles or resident accepted positions/velocities. Discovery scratch is rebuilt
on retry. Native completion, poisoning, replacement rollback and context ownership
are unchanged byte-for-byte.

Zero input bypasses discovery. One input uses the old mapping. Active lanes are
bounded by count before conversion to u32; the existing maximum count/padding and
launch arithmetic remain in force. The focused mixed-row test covers 262,145 owners,
a single-owner last tile, interleaved empty/non-empty rows, all supported blocks,
CSR/tiled layouts, and both index policies against independent CPU rows. The large
rejection test checks lowest-identity failure across blocks and exact rebuilt rows.
Existing compact-grid, accepted-state, cancellation, plane and velocity tests remain.

This argument is complemented by exact state/diagnostic hashes and hardware tests.
It does not claim that all possible failure states or physical GPU faults were induced.
