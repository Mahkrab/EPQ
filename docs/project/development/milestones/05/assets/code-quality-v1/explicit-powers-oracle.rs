use std::hint::black_box;

#[inline(never)]
fn runtime(value: f32) -> [f32; 3] {
    [value.powi(3), value.powi(6), value.powi(9)]
}

#[inline]
fn explicit(value: f32) -> [f32; 3] {
    let squared = value * value;
    let fourth = squared * squared;
    let eighth = fourth * fourth;
    [value * squared, squared * fourth, value * eighth]
}

fn main() {
    const H: f32 = 0.2;
    let expected = runtime(black_box(H)).map(f32::to_bits);
    let constant = [H.powi(3), H.powi(6), H.powi(9)].map(f32::to_bits);
    let selected = explicit(H).map(f32::to_bits);
    println!("runtime {expected:08x?}; folded powi {constant:08x?}; explicit {selected:08x?}");
    let mut bits = 0x1bc94fa8_u32;
    for _ in 0..1_000_000 {
        bits ^= bits << 13;
        bits ^= bits >> 17;
        bits ^= bits << 5;
        let value = f32::from_bits(bits);
        if value.is_finite() {
            assert_eq!(runtime(black_box(value)).map(f32::to_bits), explicit(value).map(f32::to_bits), "{bits:08x}");
        }
    }
    assert_eq!(selected, expected);
}
