#[cfg(test)]
mod render_attribution_probe {
    use super::*;
    use std::{hint::black_box, time::Instant};
    #[test]
    #[ignore = "separate staged diagnostic replay; changes intermediate traffic"]
    fn staged_replay() {
        let scene = crate::scene::load_resolved_scene(std::path::Path::new(&std::env::var("ATTRIBUTION_SCENE").unwrap()), None).unwrap();
        let mut camera = Camera::default();
        camera.fit(&scene.particles, 0.025, 960.0/540.0).unwrap();
        let (right, up, forward, distance) = camera.basis().unwrap();
        let colours = crate::presentation::ParticleColours::default().prepare(f64::from(scene.configuration.derived.particle_mass_kg)).unwrap();
        for iteration in 0..6 {
            let start=Instant::now();
            let mut relative=crate::storage::vector(scene.particles.len()).unwrap();
            let mut projected=crate::storage::vector(scene.particles.len()).unwrap();
            let mut converted=crate::storage::vector(scene.particles.len()).unwrap();
            let mut fractions=crate::storage::vector(scene.particles.len()).unwrap();
            let mut structured=crate::storage::vector(scene.particles.len()*4).unwrap();
            let mut encoded=crate::storage::vector(scene.particles.len()*16).unwrap();
            let allocation=start.elapsed().as_secs_f64();
            let start=Instant::now();
            for p in &scene.particles { relative.push(sub(position(p), camera.eye_m)); }
            let position_s=start.elapsed().as_secs_f64(); black_box(&relative);
            let start=Instant::now();
            for &d in &relative { projected.push([dot(d,right)/distance,dot(d,up)/distance,dot(d,forward)/distance]); }
            let arithmetic_s=start.elapsed().as_secs_f64(); black_box(&projected);
            let start=Instant::now();
            for p in &projected { let v=p.map(|v|v as f32); assert!(v.into_iter().all(f32::is_finite)); converted.push(v); }
            let conversion_s=start.elapsed().as_secs_f64(); black_box(&converted);
            let start=Instant::now();
            for p in &scene.particles {fractions.push(colours.fraction(p).unwrap());}
            let colour_s=start.elapsed().as_secs_f64(); black_box(&fractions);
            let start=Instant::now();
            for (p,f) in converted.iter().zip(&fractions) {structured.extend(*p); structured.push(*f);}
            let structured_s=start.elapsed().as_secs_f64(); black_box(&structured);
            let start=Instant::now();
            for v in &structured {encoded.extend_from_slice(&v.to_ne_bytes());}
            let encoding_s=start.elapsed().as_secs_f64(); black_box(&encoded);
            eprintln!("STAGED {}",serde_json::json!({"iteration":iteration,"particles":scene.particles.len(),"allocation_s":allocation,"position_s":position_s,"arithmetic_s":arithmetic_s,"conversion_s":conversion_s,"colour_s":colour_s,"structured_s":structured_s,"encoding_s":encoding_s}));
        }
    }
}
