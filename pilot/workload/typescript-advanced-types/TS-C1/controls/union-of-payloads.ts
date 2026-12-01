export type EventMap<E extends { type: string; payload: unknown }> = { [Name in E["type"]]: E["payload"] };
