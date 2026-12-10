"""Exceptions and null (Java): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` as a Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="java-errors",
    title="Exceptions and null",
    language="java",
    blurb="try/catch/finally, throwing, checked versus unchecked, custom exceptions, try-with-resources, "
    "NullPointerException, Optional and causes.",
    slides=(
        Slide(
            title="try and catch",
            text="Code that can fail goes in try. If it throws, Java jumps to the matching catch, and the program carries on after it.",
            code=r"""void main() {
    try {
        int n = Integer.parseInt("abc");
        IO.println("never printed " + n);
    } catch (NumberFormatException e) {
        IO.println("not a number: " + e.getMessage());
    }
}""",
            output='not a number: For input string: "abc"',
            point="catch the specific exception you can handle.",
        ),
        Slide(
            title="finally always runs",
            text="A finally block runs after try whether it finished, threw, or returned. It is for clean-up that must happen no matter what.",
            code=r"""String f() {
    try {
        return "from try";
    } finally {
        IO.println("finally ran");
    }
}
void main() { IO.println(f()); }""",
            output="finally ran\nfrom try",
            point="finally runs even when try returns.",
        ),
        Slide(
            title="Throwing",
            text="throw stops a method that cannot do its job. IllegalArgumentException is the standard choice for a bad argument.",
            code=r"""int withdraw(int balance, int amount) {
    if (amount <= 0) throw new IllegalArgumentException("amount must be positive");
    return balance - amount;
}
void main() {
    IO.println(withdraw(100, 30));
    try { withdraw(100, -5); }
    catch (IllegalArgumentException e) { IO.println(e.getMessage()); }
}""",
            output="70\namount must be positive",
            point="Throw early, with a message that says what was wrong.",
        ),
        Slide(
            title="Checked exceptions",
            text="Checked exceptions, such as IOException, must be caught or declared with throws. The compiler refuses code that ignores them. Unchecked ones, the RuntimeExceptions, need neither.",
            code=r"""void load() throws IOException {
    throw new IOException("disk not found");
}
void main() {
    try {
        load();
    } catch (IOException e) {
        IO.println("handled: " + e.getMessage());
    }
}""",
            output="handled: disk not found",
            point="Checked: the compiler makes you deal with it.",
        ),
        Slide(
            title="Catching several kinds",
            text="One catch can name several exception types joined with |. getClass().getSimpleName() tells you which one actually happened.",
            code=r"""void main() {
    try {
        Object o = "text";
        Integer i = (Integer) o;
    } catch (ClassCastException | NullPointerException e) {
        IO.println(e.getClass().getSimpleName());
    }
}""",
            output="ClassCastException",
            point="catch (A | B e) handles two kinds the same way.",
        ),
        Slide(
            title="Your own exception",
            text="Extend Exception (checked) or RuntimeException (unchecked) to make an error type for your domain. Extra fields give the catcher details.",
            code=r"""class InsufficientFunds extends Exception {
    final int shortBy;
    InsufficientFunds(int shortBy) { super("short by " + shortBy); this.shortBy = shortBy; }
}
void pay(int balance, int cost) throws InsufficientFunds {
    if (cost > balance) throw new InsufficientFunds(cost - balance);
}
void main() {
    try { pay(20, 50); } catch (InsufficientFunds e) { IO.println(e.getMessage()); }
}""",
            output="short by 30",
            point="Custom exceptions name your domain's failures.",
        ),
        Slide(
            title="try-with-resources",
            text="Resources such as files must be closed. Declared in try ( ... ), they are closed automatically in reverse order, even if an exception is thrown.",
            code=r"""record Res(String name) implements AutoCloseable {
    Res { IO.println("open " + name); }
    public void close() { IO.println("close " + name); }
}
void main() {
    try (var a = new Res("a"); var b = new Res("b")) {
        IO.println("using both");
    }
}""",
            output="open a\nopen b\nusing both\nclose b\nclose a",
            point="try (resource) closes it for you, last opened first closed.",
        ),
        Slide(
            title="NullPointerException",
            text="Calling a method on null throws NullPointerException. Modern Java's message says which call failed, which points straight at the null value.",
            code=r"""void main() {
    String s = null;
    try {
        IO.println(s.length());
    } catch (NullPointerException e) {
        IO.println(e.getMessage().startsWith("Cannot invoke \"String.length()\""));
    }
}""",
            output="true",
            point="Read the NPE message: it names the call made on null.",
        ),
        Slide(
            title="Optional instead of null",
            text="A method that might find nothing can return Optional. The caller must unwrap it, so 'not found' cannot be forgotten the way a null can.",
            code=r"""Optional<String> find(String key) {
    return key.equals("a") ? Optional.of("apple") : Optional.empty();
}
void main() {
    IO.println(find("a").orElse("none"));
    IO.println(find("z").orElse("none"));
    IO.println(find("a").map(String::toUpperCase).orElse(""));
}""",
            output="apple\nnone\nAPPLE",
            point="Return Optional for 'maybe nothing'; never return null lists.",
        ),
        Slide(
            title="Fail fast on null",
            text="Objects.requireNonNull throws straight away, at the point the null arrived, rather than later somewhere confusing.",
            code=r"""record User(String name) {
    User { Objects.requireNonNull(name, "name must not be null"); }
}
void main() {
    try { new User(null); }
    catch (NullPointerException e) { IO.println(e.getMessage()); }
}""",
            output="name must not be null",
            point="Reject null at the door, not deep inside the code.",
        ),
        Slide(
            title="Wrapping with a cause",
            text="When you catch a low-level exception and throw a clearer one, pass the original as the cause. The stack trace then tells the whole story.",
            code=r"""void main() {
    try {
        try { Integer.parseInt("x"); }
        catch (NumberFormatException e) { throw new IllegalStateException("bad config", e); }
    } catch (IllegalStateException e) {
        IO.println(e.getMessage() + " <- " + e.getCause().getClass().getSimpleName());
    }
}""",
            output="bad config <- NumberFormatException",
            point="new SomeException(message, cause) keeps the original.",
        ),
        Slide(
            title="Do not swallow exceptions",
            text="catch (Exception e) {} hides every failure, bugs included. Catch only the narrow exception you expect and can recover from.",
            code=r"""int parseOr(String s, int fallback) {
    try {
        return Integer.parseInt(s.strip());
    } catch (NumberFormatException e) {
        return fallback;
    }
}
void main() { IO.println(parseOr(" 42 ", 0) + " " + parseOr("x", 0)); }""",
            output="42 0",
            point="Catch narrowly; never leave an empty catch (Exception e).",
        ),
    ),
)
