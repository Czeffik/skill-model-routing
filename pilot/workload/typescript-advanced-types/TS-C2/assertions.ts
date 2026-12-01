import type { Equal, Expect, Shape } from "./assert";
import type { PublicFields } from "./src/solution";

type User = { _token: string; readonly party_id: number; nickname?: string };
type Task = { _id: 1; stage: "ready"; readonly deadline?: 3 };

type Keys = Expect<Equal<keyof PublicFields<User>, "party_id" | "nickname">>; // check: prefix-only
type Modifiers = Expect<Equal<Shape<PublicFields<User>>, { readonly party_id: number; nickname?: string }>>; // check: field-modifiers
type TaskShape = Expect<Equal<Shape<PublicFields<Task>>, { stage: "ready"; readonly deadline?: 3 }>>; // check: unrelated-fields
type Empty = Expect<Equal<keyof PublicFields<{ _one: 1; _: 2 }>, never>>; // check: no-public-keys
declare let user: PublicFields<User>;
user.party_id = 9; // check: readonly-write rejects TS2540
const valid: PublicFields<User> = { party_id: 3 }; // check: optional-field
