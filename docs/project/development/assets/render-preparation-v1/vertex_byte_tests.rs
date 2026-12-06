#[cfg(test)]
mod vertex_byte_tests {
    use super::vertex_bytes;
    #[test]
    fn native_vertex_view_matches_original_encoder_for_all_layouts_and_bit_patterns() {
        let edge_bits=[0,0x80000000,1,0x80000001,0x007fffff,0x00800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc00000,0x7f800001,0xffc12345,0x3f800001];
        let values:Vec<_>=(0..4*1_048_579usize).map(|i| if i<edge_bits.len(){f32::from_bits(edge_bits[i])}else{f32::from_bits((i as u32).wrapping_mul(0x9e3779b9))}).collect();
        for count in [0,1,3,4,5,12,15,31,124,4099,65536*4,values.len()] {
            let floats=&values[..count];let expected:Vec<_>=floats.iter().flat_map(|v|v.to_ne_bytes()).collect();let actual=vertex_bytes(floats);
            assert_eq!(actual,expected,"float count {count}");assert_eq!(actual.as_ptr(),floats.as_ptr().cast::<u8>());assert_eq!(actual.len(),size_of_val(floats));
        }
        // Empty geometry still reaches the unchanged three-float sentinel.
        assert_eq!(vertex_bytes(&[0.0;3]),[0;12]);
        // Consecutive views borrow precisely their slice: no retained stale tail.
        for count in [4099,1,0,31,values.len(),3] {assert_eq!(vertex_bytes(&values[..count]).len(),count*4);}
        assert_eq!(vertex_bytes(&values[1..16]),values[1..16].iter().flat_map(|v|v.to_ne_bytes()).collect::<Vec<_>>());
    }
}
