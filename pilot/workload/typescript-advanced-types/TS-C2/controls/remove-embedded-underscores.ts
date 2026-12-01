export type PublicFields<T> = { [K in keyof T as K extends `${string}_${string}` ? never : K]: T[K] };
