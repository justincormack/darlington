#![no_std]
use core::arch::x86_64::*;
#[inline]
unsafe fn count(t:__m256i,x:__m256i)->__m256i {
    _mm256_sad_epu8(_mm256_shuffle_epi8(t,x),_mm256_setzero_si256())
}
#[allow(improper_ctypes_definitions)]
#[no_mangle]
pub unsafe extern "C" fn work(t:__m256i,x:__m256i,prior:__m256i)->__m256i {
    _mm256_add_epi64(prior,count(t,x))
}
