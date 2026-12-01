export type PublicFields<T> = { -readonly [K in keyof T as K extends `_${string}` ? never : K]-?: T[K] };
