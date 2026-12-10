"""Type Tools (TypeScript): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="ts-utility",
    title="Type Tools",
    language="typescript",
    blurb="Partial, Required, Pick, Omit, Readonly, ReturnType, typeof, mapped, conditional and template literal types, satisfies.",
    slides=(
        Slide(
            title="Partial for updates",
            text="Partial<T> makes every field optional. It is the natural type for a patch: only the fields being changed.",
            code=r"""type User = { name: string; age: number; city: string };
function update(u: User, patch: Partial<User>): User {
  return { ...u, ...patch };
}
const ada: User = { name: "Ada", age: 36, city: "London" };
console.log(update(ada, { city: "Leeds" }));""",
            output="{ name: 'Ada', age: 36, city: 'Leeds' }",
            point="Partial<T>: same fields, all optional.",
        ),
        Slide(
            title="Pick and Omit",
            text="Pick keeps the named fields; Omit keeps everything else. Both derive a new type from an existing one, so they stay in step when it changes.",
            code=r"""type User = { id: number; name: string; password: string };
type PublicUser = Omit<User, "password">;
type Login = Pick<User, "name" | "password">;
const toPublic = ({ password, ...rest }: User): PublicUser => rest;
console.log(toPublic({ id: 1, name: "Ada", password: "x" }));
const login: Login = { name: "Ada", password: "x" };
console.log(Object.keys(login));""",
            output="{ id: 1, name: 'Ada' }\n[ 'name', 'password' ]",
            point="Derive types instead of copying fields by hand.",
        ),
        Slide(
            title="Required and Readonly",
            text="Required<T> removes every ? from T. Readonly<T> marks every field read-only. Both are checked before running and leave the object unchanged at run time.",
            code=r"""type Opts = { port?: number; host?: string };
const defaults: Required<Opts> = { port: 8080, host: "localhost" };
const frozen: Readonly<Required<Opts>> = { ...defaults, port: 3000 };
// frozen.port = 1  is refused: port is read-only
console.log(frozen.port, frozen.host);""",
            output="3000 localhost",
            point="Required removes ?; Readonly adds readonly.",
        ),
        Slide(
            title="typeof and ReturnType",
            text="typeof in a type position reads the type of a value. ReturnType then pulls out what a function returns, so a type can be derived from working code.",
            code=r"""function makeUser(name: string) {
  return { name, createdAt: 0, admin: false };
}
type User = ReturnType<typeof makeUser>;
const u: User = { name: "Ada", createdAt: 5, admin: true };
console.log(Object.keys(u).length);""",
            output="3",
            point="Let the code be the source of truth; derive the type from it.",
        ),
        Slide(
            title="Mapped types",
            text="A mapped type loops over the keys of another type and builds a field for each. This is how Partial and Readonly are written in the standard library.",
            code=r"""type Flags<T> = { [K in keyof T]: boolean };
type Settings = { dark: string; lang: string };
const changed: Flags<Settings> = { dark: true, lang: false };
const which = Object.entries(changed).filter(([, v]) => v).map(([k]) => k);
console.log(which);""",
            output="[ 'dark' ]",
            point="{ [K in keyof T]: ... } builds a type field by field.",
        ),
        Slide(
            title="Conditional types",
            text="A extends B ? X : Y picks a type based on another. Combined with infer it can pull a type out of another type, such as the item type of an array.",
            code=r"""type ItemOf<T> = T extends (infer U)[] ? U : never;
type IsString<T> = T extends string ? "yes" : "no";
const item: ItemOf<number[]> = 5;          // number
const answer: IsString<"hi"> = "yes";
console.log(item, answer);""",
            output="5 yes",
            point="Conditional types are if-statements that run on types.",
        ),
        Slide(
            title="Template literal types",
            text="Backtick syntax also works on types, joining string literal types. A union inside produces every combination.",
            code=r"""type Side = "top" | "bottom";
type Edge = "left" | "right";
type Corner = `${Side}-${Edge}`;   // 4 combinations
const corners: Corner[] = ["top-left", "top-right", "bottom-left", "bottom-right"];
type Getter = `get${Capitalize<"name">}`;
const g: Getter = "getName";
console.log(corners.length, g);""",
            output="4 getName",
            point="Template literal types build string unions from parts.",
        ),
        Slide(
            title="satisfies",
            text="An annotation widens a value to the declared type and forgets the details. satisfies checks the value against the type but keeps its exact inferred type.",
            code=r"""type Theme = Record<string, string | number>;
const theme = {
  primary: "#3366ff",
  radius: 4,
} satisfies Theme;
console.log(theme.primary.toUpperCase(), theme.radius * 2);""",
            output="#3366FF 8",
            point="satisfies: check against a type without losing precision.",
        ),
        Slide(
            title="Record with a key union",
            text="Record<Union, V> requires a value for every member of the union. Forget one and the checker complains, so lookup tables stay complete.",
            code=r"""type Level = "info" | "warn" | "error";
const prefix: Record<Level, string> = {
  info: "i",
  warn: "!",
  error: "x",
};
const log = (lvl: Level, msg: string) => console.log(`[${prefix[lvl]}] ${msg}`);
log("warn", "disk low");""",
            output="[!] disk low",
            point="Record<Union, V>: a checked entry for every case.",
        ),
        Slide(
            title="Parameters and Awaited",
            text="Parameters<F> gives a function's argument types as a tuple, and Awaited<P> unwraps a promise type. Handy for wrapping other people's functions.",
            code=r"""async function fetchUser(id: number, full: boolean) {
  return { id, full };
}
type Args = Parameters<typeof fetchUser>;              // [number, boolean]
type Data = Awaited<ReturnType<typeof fetchUser>>;    // { id; full }
const args: Args = [7, true];
const d: Data = await fetchUser(...args);
console.log(d);""",
            output="{ id: 7, full: true }",
            point="Parameters, ReturnType, Awaited: take types apart.",
        ),
        Slide(
            title="Extract and Exclude",
            text="Exclude<U, X> removes members from a union, and Extract<U, X> keeps only the matching ones. NonNullable removes null and undefined.",
            code=r"""type Event = "click" | "keydown" | "keyup" | "scroll";
type KeyEvent = Extract<Event, `key${string}`>;   // "keydown" | "keyup"
type Other = Exclude<Event, KeyEvent>;           // "click" | "scroll"
type Name = NonNullable<string | null>;           // string
const k: KeyEvent = "keyup";
const o: Other = "scroll";
const n: Name = "Ada";
console.log(k, o, n);""",
            output="keyup scroll Ada",
            point="Exclude and Extract filter unions.",
        ),
        Slide(
            title="Keep type tricks readable",
            text="Type-level code is still code someone must read. Name each step, and stop when a simple explicit type would say the same thing.",
            code=r"""type ApiUser = { id: number; name: string; password: string; token: string };
// Clear: each step named
type Secret = "password" | "token";
type SafeUser = Omit<ApiUser, Secret>;
const s: SafeUser = { id: 1, name: "Ada" };
console.log(s);""",
            output="{ id: 1, name: 'Ada' }",
            point="Clever types that nobody can read are a maintenance cost.",
        ),
    ),
)
