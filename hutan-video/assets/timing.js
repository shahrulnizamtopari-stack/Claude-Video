// Cut times are evenly spaced until the voice is recorded.
export const N = 24, LEN = 2.75, CUTS = [...Array(N)].map((_, i) => i * LEN), END = N * LEN;
