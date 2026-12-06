//! Opt-in same-device fixtures for CPU vertex input changes and graphics consumers.
#![cfg(feature = "render")]
use maelstrom::{
    math::Vec3,
    presentation::ParticleColours,
    render::{BoundaryLines, Camera, DrawScene, Graphics, GraphicsSelection, ParticleRenderer},
    scene::Particle,
};
use sha2::{Digest, Sha256};
use std::{
    alloc::{GlobalAlloc, Layout, System},
    cell::Cell,
    sync::mpsc,
    time::Duration,
};

// A test-only allocator rejects one centre-sized reservation on this thread.
// Other threads and driver allocations remain untouched.
struct FailingAllocator;
thread_local! { static FAIL_SIZE: Cell<usize> = const { Cell::new(0) }; }
#[global_allocator]
static ALLOCATOR: FailingAllocator = FailingAllocator;
unsafe impl GlobalAlloc for FailingAllocator {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        if FAIL_SIZE
            .try_with(|s| {
                if s.get() == layout.size() {
                    s.set(0);
                    true
                } else {
                    false
                }
            })
            .unwrap_or(false)
        {
            return std::ptr::null_mut();
        }
        // SAFETY: the unchanged allocator layout is forwarded to System.
        unsafe { System.alloc(layout) }
    }
    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        // SAFETY: allocations returned by this allocator come from System.
        unsafe { System.dealloc(ptr, layout) }
    }
    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, size: usize) -> *mut u8 {
        // SAFETY: the allocation and unchanged layout came from System.
        unsafe { System.realloc(ptr, layout, size) }
    }
}
struct Target {
    colour: wgpu::Texture,
    depth: wgpu::Texture,
    readback: wgpu::Buffer,
    width: u32,
    height: u32,
}
impl Target {
    fn new(g: &Graphics, width: u32, height: u32) -> Self {
        Self {
            colour: g.device.create_texture(&wgpu::TextureDescriptor {
                label: Some("render preparation fixture"),
                size: wgpu::Extent3d {
                    width,
                    height,
                    depth_or_array_layers: 1,
                },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: wgpu::TextureFormat::Rgba8UnormSrgb,
                usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
                view_formats: &[],
            }),
            depth: g.depth(width, height).unwrap(),
            readback: g.device.create_buffer(&wgpu::BufferDescriptor {
                label: None,
                size: u64::from(width) * u64::from(height) * 4,
                usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
                mapped_at_creation: false,
            }),
            width,
            height,
        }
    }
    fn draw(
        &self,
        g: &Graphics,
        scene: &DrawScene<'_>,
        overlay: &[f32],
    ) -> Result<(), maelstrom::render::RenderError> {
        g.draw(
            &self.colour.create_view(&Default::default()),
            &self.depth.create_view(&Default::default()),
            scene,
            overlay,
        )
    }
    fn hash(&self, g: &Graphics) -> String {
        let mut e = g.device.create_command_encoder(&Default::default());
        e.copy_texture_to_buffer(
            wgpu::TexelCopyTextureInfo {
                texture: &self.colour,
                mip_level: 0,
                origin: wgpu::Origin3d::ZERO,
                aspect: wgpu::TextureAspect::All,
            },
            wgpu::TexelCopyBufferInfo {
                buffer: &self.readback,
                layout: wgpu::TexelCopyBufferLayout {
                    offset: 0,
                    bytes_per_row: Some(self.width * 4),
                    rows_per_image: Some(self.height),
                },
            },
            wgpu::Extent3d {
                width: self.width,
                height: self.height,
                depth_or_array_layers: 1,
            },
        );
        g.queue.submit([e.finish()]);
        let (tx, rx) = mpsc::sync_channel(1);
        self.readback
            .map_async(wgpu::MapMode::Read, .., move |r| tx.send(r).unwrap());
        g.device
            .poll(wgpu::PollType::Wait {
                submission_index: None,
                timeout: Some(Duration::from_secs(30)),
            })
            .unwrap();
        rx.recv_timeout(Duration::from_secs(30)).unwrap().unwrap();
        let mapped = self.readback.get_mapped_range(..).unwrap();
        let digest = Sha256::digest(&mapped)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        drop(mapped);
        self.readback.unmap();
        digest
    }
}
fn graphics() -> Graphics {
    pollster::block_on(Graphics::new(
        &Graphics::instance(),
        GraphicsSelection::default(),
        None,
        wgpu::TextureFormat::Rgba8UnormSrgb,
    ))
    .unwrap()
}
fn particle(i: usize) -> Particle {
    Particle {
        identity: i as u64,
        position_m: Vec3::new(
            (i % 31) as f32 / 32.0 - 0.5,
            ((i / 31) % 31) as f32 / 32.0 - 0.5,
            ((i / 961) % 31) as f32 / 32.0 - 0.5,
        ),
        velocity_m_s: Vec3::new((i % 7) as f32 - 3.0, 0.25, -0.5),
    }
}
#[test]
#[ignore = "requires explicit hardware adapter; compare EQUIV records across independent sources"]
fn hardware_render_preparation_exact_frames_and_recoverable_errors() {
    let mut g = graphics();
    eprintln!("ADAPTER {:?}", g.adapter_info);
    let mut target = Target::new(&g, 256, 128);
    let empty = BoundaryLines::new(&[], &[], 0.05).unwrap();
    let boundary = BoundaryLines {
        lower_m: [-1.0; 3],
        upper_m: [1.0; 3],
        vertices_m: vec![
            [-0.8, -0.6, 0.0],
            [0.8, 0.6, 0.0],
            [0.8, -0.6, 0.0],
            [-0.8, 0.6, 0.0],
        ],
    };
    let overlay = [
        -0.9, -0.9, 1.0, 0.0, 0.0, -0.6, -0.9, 0.0, 1.0, 0.0, -0.9, -0.6, 0.0, 0.0, 1.0,
    ];
    let colours = [
        ParticleColours::default(),
        ParticleColours::Fixed {
            colour: "#019aff".into(),
        },
        ParticleColours::KineticEnergy {
            min_energy_j: 0.01,
            max_energy_j: 4.0,
        },
    ];
    let mut sequence = 0;
    for renderer in [
        ParticleRenderer::Indexed,
        ParticleRenderer::Impostor,
        ParticleRenderer::Low,
        ParticleRenderer::Adaptive,
    ] {
        g.set_particle_renderer(renderer);
        for n in [0, 1, 31, 1027, 65536, 1048579, 1, 0, 33] {
            let mut particles: Vec<_> = (0..n).map(particle).collect();
            // Indexed million-instance fixtures are covered by byte equivalence;
            // use the actual impostor path for the large pixel fixture.
            if n > 65536 && renderer != ParticleRenderer::Impostor {
                continue;
            }
            for (colour_index, colour) in colours.iter().enumerate() {
                let camera = Camera {
                    eye_m: [0.0, 0.0, 2.0],
                    target_m: [0.0; 3],
                    vertical_fov_deg: 65.0,
                    near_m: 0.1,
                    far_m: 100.0,
                    ..Camera::default()
                };
                for translated in [false, true] {
                    let mut camera = camera.clone();
                    if translated {
                        camera.eye_m[0] += 0.25;
                        camera.target_m[0] += 0.25;
                    }
                    let lines = if translated { &boundary } else { &empty };
                    let overlay = if translated { &overlay[..] } else { &[] };
                    let scene = DrawScene {
                        particles: &particles,
                        boundaries: lines,
                        radius_m: 0.007,
                        camera: &camera,
                        colours: colour,
                        particle_mass_kg: 0.5,
                        width: target.width,
                        height: target.height,
                    };
                    let scope = g.device.push_error_scope(wgpu::ErrorFilter::Validation);
                    target.draw(&g, &scene, overlay).unwrap();
                    let hash = target.hash(&g);
                    assert!(pollster::block_on(scope.pop()).is_none());
                    eprintln!(
                        "EQUIV {sequence} {renderer:?} {n} {colour_index} {translated} {hash}"
                    );
                    sequence += 1;
                }
            }
            if !particles.is_empty() {
                let camera = Camera {
                    eye_m: [0.0, 0.0, 2.0],
                    target_m: [0.0; 3],
                    near_m: 0.1,
                    far_m: 100.0,
                    ..Camera::default()
                };
                particles[0].position_m.z = 1.9; // near-plane indexed fallback
                let mut scene = DrawScene {
                    particles: &particles,
                    boundaries: &boundary,
                    radius_m: 0.01,
                    camera: &camera,
                    colours: &colours[0],
                    particle_mass_kg: 1.0,
                    width: 256,
                    height: 128,
                };
                target.draw(&g, &scene, &overlay).unwrap();
                eprintln!("EQUIV {sequence} near {renderer:?} {n} {}", target.hash(&g));
                sequence += 1;
                scene.radius_m = f64::NAN;
                assert!(target.draw(&g, &scene, &[]).is_err());
            }
        }
    }
    let mut particles = vec![particle(0), particle(1)];
    let camera = Camera::default();
    macro_rules! scene {
        ($p:expr) => {
            DrawScene {
                particles: $p,
                boundaries: &empty,
                radius_m: 0.025,
                camera: &camera,
                colours: &colours[0],
                particle_mass_kg: 1.0,
                width: 256,
                height: 128,
            }
        };
    }
    particles[1].identity = 0;
    assert!(
        target
            .draw(&g, &scene!(&particles), &[])
            .unwrap_err()
            .to_string()
            .contains("ascending")
    );
    particles[1].identity = 1;
    particles[0].position_m.x = f32::NAN;
    assert!(target.draw(&g, &scene!(&particles), &[]).is_err());
    particles[0].position_m.x = f32::INFINITY;
    assert!(target.draw(&g, &scene!(&particles), &[]).is_err());
    particles[0] = particle(0);
    particles[0].velocity_m_s.x = f32::INFINITY;
    let invalid = DrawScene {
        colours: &colours[2],
        ..scene!(&particles)
    };
    assert!(target.draw(&g, &invalid, &[]).is_err());
    particles[0] = particle(0);
    assert!(target.draw(&g, &scene!(&particles), &[0.0]).is_err());
    let many: Vec<_> = (0..1027).map(particle).collect();
    FAIL_SIZE.with(|s| s.set(many.len() * 16));
    let error = target.draw(&g, &scene!(&many), &[]).unwrap_err();
    FAIL_SIZE.with(|s| assert_eq!(s.get(), 0));
    assert!(error.to_string().contains("particle draw allocation"));
    target.draw(&g, &scene!(&many), &[]).unwrap();
    eprintln!("EQUIV allocation-retry {}", target.hash(&g));
    for value in [
        1e10_f32,
        1e20,
        f32::MAX / 16.0,
        f32::from_bits(0x3f800001),
        -1e20,
    ] {
        let p = vec![Particle {
            position_m: Vec3::new(value, -value, value),
            ..particle(0)
        }];
        target.draw(&g, &scene!(&p), &[]).unwrap();
        eprintln!(
            "EQUIV coordinate {:08x} {}",
            value.to_bits(),
            target.hash(&g)
        );
    }
    drop(target);
    target = Target::new(&g, 128, 256);
    let camera = Camera::default();
    let scene = DrawScene {
        particles: &particles,
        boundaries: &boundary,
        radius_m: 0.025,
        camera: &camera,
        colours: &colours[0],
        particle_mass_kg: 1.0,
        width: 128,
        height: 256,
    };
    target.draw(&g, &scene, &overlay).unwrap();
    eprintln!("EQUIV resized {}", target.hash(&g));
    assert!(g.depth(0, 128).is_err());
    assert!(g.depth(u32::MAX, 128).is_err());
    g.device.destroy();
    assert!(g.check().is_err());
    assert!(target.draw(&g, &scene, &overlay).is_err());
    // A new instance must be independent after explicit resource destruction.
    let g = graphics();
    let target = Target::new(&g, 128, 256);
    target.draw(&g, &scene, &overlay).unwrap();
    eprintln!("EQUIV recreated {}", target.hash(&g));
}
