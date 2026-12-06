
#[test]
#[ignore = "requires an explicitly selected CUDA hardware test run"]
fn hardware_fill_scheduling_preserves_interleaved_empty_rows_and_tail_tiles() {
    // Permute identities across dense and isolated cells. Adjacent output lanes
    // alternate between different row lengths, including empty rows, and the
    // final tile has one owner. Neither spatial index may change logical rows.
    for count in [1025, 262_145] {
    let points: Vec<_> = (0..count)
        .map(|i| {
            let j = (i * 73) % count;
            if j < 512 {
                Vec3::new((j % 8) as f32 * 0.2, (j / 8) as f32 * 0.2, 0.0)
            } else {
                let k = j - 512;
                let (width, height, origin) = if count > 1025 { (64, 64, 20.0) } else { (9, 8, 0.0) };
                Vec3::new(
                    20.0 + (k % width) as f32 * 1.2,
                    origin + (k / width % height) as f32 * 1.2,
                    origin + (k / (width * height)) as f32 * 1.2,
                )
            }
        })
        .collect();
    let expected = if count < 2000 { crate::neighbours::brute_force(&points, 1.0) } else { crate::neighbours::uniform_grid(&points, 1.0) }.unwrap();
    for threads in [32, 64, 128, 256] {
        for force_sorted in [false, true] {
            let mut gpu = CudaSolver::new(0, threads).unwrap();
            gpu.force_sorted = force_sorted;
            for tiled in [false, true] {
                let (s, actual) = rows(&mut gpu, &points, tiled);
                assert_eq!(s.grid_cells == 0, force_sorted);
                for (owner, row) in actual.iter().enumerate() {
                    assert_eq!(row, expected.for_particle(owner).unwrap());
                }
                assert!(actual.iter().any(Vec::is_empty));
                assert!(actual.iter().any(|row| row.len() > 32));
            }
        }
    }
}
}

#[test]
#[ignore = "requires an explicitly selected CUDA hardware test run"]
fn hardware_large_fill_rejection_keeps_lowest_identity_and_exact_retry() {
    let count = 262_145;
    let points: Vec<_> = (0..count)
        .map(|i| Vec3::new(
            (i % 64) as f32 * 1.25,
            (i / 64 % 64) as f32 * 1.25,
            (i / 4096) as f32 * 1.25,
        ))
        .collect();
    for threads in [32, 128, 256] {
        let mut gpu = CudaSolver::new(0, threads).unwrap();
        gpu.force_sorted = false;
        let (s, before) = rows(&mut gpu, &points, true);
        assert_ne!(s.grid_cells, 0);
        assert!(before.iter().all(Vec::is_empty));
        // Every block contains invalid rows, including the single-owner tail.
        // The lowest identity must still win, before sorting can access rows.
        gpu.context.inner.upload(13, &vec![s.entries + 1; count + 1]).unwrap();
        assert_eq!(gpu.context.inner.checked_launch(s, 12, threads).unwrap(), 52);
        gpu.context.inner.begin_attempt().unwrap();
        assert_eq!(before, rows(&mut gpu, &points, true).1);
    }
}
