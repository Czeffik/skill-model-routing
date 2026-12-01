export type EnabledValues<C extends { [K in keyof C]: { enabled: boolean; value: unknown } }> = { [K in keyof C as C[K]["enabled"] extends true ? K : never]: C[keyof C]["value"] };
