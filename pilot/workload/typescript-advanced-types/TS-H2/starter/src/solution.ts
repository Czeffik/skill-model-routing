export type EnabledValues<C extends { [K in keyof C]: { enabled: boolean; value: unknown } }> = unknown;
