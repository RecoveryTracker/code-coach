"""React and React Native: the questions a front-end or mobile interview asks to see whether you know how React thinks.

The code behaviour these answers describe (batching, keys, effect order, StrictMode, memo) is held to React 19 by the
React tab's questions and the React slides; React Native's answers are prose from its documentation, since React
Native cannot run on this machine."""
from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="react",
        name="React",
        blurb="Components, JSX, props and state, rendering and re-rendering, hooks and their rules, effects, keys, "
              "memoising, context and the server side of React 19.",
        order=260,
        group="Web",
        questions=(
            _q(
                "What is React, and what problem does it solve?",
                "React is a JavaScript library for building user interfaces out of components. Instead of "
                "writing the steps that change the page, you write what the page should look like for a given "
                "state, and React works out the smallest set of DOM changes to get there. That makes the user "
                "interface a function of its data, which is far easier to reason about than a page edited by "
                "hand from a hundred event handlers.",
                "What does declarative mean here, compared with imperative DOM code?",
            ),
            _q(
                "What is JSX, and what does it turn into?",
                "JSX is a syntax extension that lets you write tags inside JavaScript. A compiler such as Babel, "
                "esbuild or TypeScript turns each tag into a function call that builds a plain object describing "
                "an element: its type, its props and its children. Because it is JavaScript underneath, braces "
                "hold any expression, attributes use camelCase names such as className and onClick, and a "
                "component must return one root, or a fragment.",
            ),
            _q(
                "What is the difference between props and state?",
                "Props are the inputs a parent passes to a component, and the component must treat them as read "
                "only. State is memory a component owns, created with useState, and changing it through its "
                "setter asks React to render that component again. A good rule is that anything which can be "
                "worked out from props or other state should be calculated during render rather than stored as "
                "state of its own.",
                "Where should state live when two sibling components need it?",
            ),
            _q(
                "What happens when you call a state setter?",
                "The setter does not change the variable you are holding: that value is fixed for the current "
                "render. It queues an update and asks React to render the component again, and in that next "
                "render useState returns the new value. React batches every update made in the same event, so "
                "three calls give one render, and passing a function such as setCount(c => c + 1) lets each "
                "update build on the one before it.",
            ),
            _q(
                "What causes a component to re-render?",
                "A component renders again when its own state changes, when a context it reads changes, or when "
                "its parent renders. The last one surprises people: a child renders with its parent even if its "
                "props are identical, unless it is wrapped in memo. Rendering only means calling the function and "
                "comparing results; React then touches the real DOM only where the output actually differs.",
                "How would you find out why a component rendered?",
            ),
            _q(
                "What are the rules of hooks, and why do they exist?",
                "Hooks may only be called at the top level of a component or of another hook, never inside a "
                "condition, a loop or a nested function, and only from React functions. React does not know hooks "
                "by name: it matches each call to its stored state by the order of the calls in every render. If "
                "a condition skipped one call, every later hook would be handed the wrong state.",
            ),
            _q(
                "What is useEffect for, and when does it run?",
                "useEffect synchronises a component with something outside React, such as a subscription, a timer, "
                "the document title or a network request. It runs after the render has been committed to the "
                "page. With no dependency list it runs after every render, with an empty list only after the "
                "first, and with values in the list whenever one of them has changed since the last run. It may "
                "return a cleanup function, which runs before the next run and when the component goes away.",
                "Why is fetching in an effect without cleanup a race condition?",
            ),
            _q(
                "Why does StrictMode run effects twice in development?",
                "In development, StrictMode mounts each component, unmounts it and mounts it again, so every "
                "effect runs, cleans up and runs again. It does this on purpose to expose effects whose cleanup "
                "does not undo what they did, such as a subscription that is never removed. Production builds do "
                "it once. The fix is never to remove StrictMode but to write a cleanup that makes running twice "
                "harmless.",
            ),
            _q(
                "Why do list items need keys, and why is the index a poor key?",
                "When a list changes, React matches old items to new ones by key to decide which elements to keep, "
                "move, add or remove. A key must be stable and unique among siblings, usually an id from the data. "
                "With the index as key, inserting at the front shifts every index, so React reuses the wrong "
                "element for each row and its state, such as the text in an input or a checkbox, stays where it "
                "was while the data moves.",
            ),
            _q(
                "What are controlled and uncontrolled inputs?",
                "A controlled input gets its value from React state and reports every change through onChange, so "
                "React is the single source of truth and you can validate or transform each keystroke. An "
                "uncontrolled input keeps its own value in the DOM, perhaps started with defaultValue, and you read "
                "it when you need it, through a ref or a form submission. Giving an input value without onChange "
                "makes it read only.",
            ),
            _q(
                "What are memo, useMemo and useCallback, and when are they worth it?",
                "memo wraps a component so it skips a parent's render when all its props are the same as last "
                "time, compared with Object.is. useMemo keeps the result of a calculation between renders and "
                "useCallback keeps the same function object, both until a dependency changes. They are worth it "
                "for slow calculations and for props passed to memoised children; elsewhere they add work and "
                "noise, and the React Compiler can now insert most of them for you.",
                "Why does passing an inline object to a memo component defeat it?",
            ),
            _q(
                "What is useRef, and how is it different from state?",
                "useRef returns an object whose current property survives between renders. Changing current does "
                "not cause a render, which makes a ref right for values the screen does not show, such as a timer "
                "id or the previous value of something. Passed to an element's ref prop, it receives the real DOM "
                "node, for focusing or measuring. Reading or writing a ref during rendering is a mistake; do it in "
                "effects and event handlers.",
            ),
            _q(
                "What is context, and what is its cost?",
                "Context lets a component provide a value that any component below it can read with useContext, "
                "without passing it through every level as props. It suits values many components need, such as "
                "the theme, the signed-in user or the language. The cost is that every component reading the "
                "context renders again whenever its value changes, so a provider that builds a new object on every "
                "render makes all its readers render too.",
            ),
            _q(
                "What is lifting state up?",
                "When two components need the same changing value, you move the state to their closest common "
                "parent and pass it down: the value as a prop to the one that shows it and a function that "
                "changes it to the one that edits it. There is then one source of truth instead of two copies "
                "drifting apart. If the value has to travel through many levels, context or a state library "
                "becomes the next step.",
            ),
            _q(
                "What are Server Components and Server Actions in React 19?",
                "Server Components run only on the server, at build or request time, so they can read a database "
                "or the file system directly and send finished output to the browser with none of their own "
                "JavaScript. They cannot use state or effects; components that need interactivity are marked with "
                "the use client directive. Server Actions are async functions marked use server that a form or a "
                "client component can call, with the framework handling the request. You use them through a "
                "framework such as Next.js.",
            ),
            _q(
                "What is reconciliation, and what is the virtual DOM?",
                "Each render produces a tree of plain element objects, often called the virtual DOM. Reconciliation "
                "is React comparing the new tree with the previous one to find what changed. It assumes elements "
                "of a different type produce different trees, so it replaces them wholesale, and it uses keys to "
                "match children in lists. Only the differences are then applied to the real DOM, in the commit "
                "phase.",
            ),
        ),
    ),
    Topic(
        id="react-native",
        name="React Native",
        blurb="React for phone apps: native views instead of the DOM, styling with Flexbox, lists, platform code, "
              "navigation, the New Architecture and Expo.",
        order=270,
        group="Web",
        questions=(
            _q(
                "What is React Native, and how is it different from React on the web?",
                "React Native lets you write iOS and Android apps with React components in JavaScript or "
                "TypeScript. The components, state, props and hooks work the same way, but instead of rendering "
                "DOM elements it renders the platform's own native views. So there is no HTML and no CSS: you use "
                "components such as View, Text, Image and ScrollView, and style them with JavaScript objects.",
                "What does learn once, write anywhere mean, compared with write once, run anywhere?",
            ),
            _q(
                "What are View and Text, and why must all text sit inside Text?",
                "View is the basic container, like a div: it handles layout, style and touches, and maps to a "
                "UIView on iOS and an android.view on Android. Text is the only component that can show strings, "
                "because native platforms draw text with dedicated text views. Putting a bare string directly in a "
                "View raises an error, which is the most common surprise for someone coming from the web.",
            ),
            _q(
                "How does styling work in React Native?",
                "Styles are JavaScript objects with camelCase property names, usually created with "
                "StyleSheet.create and passed to a component's style prop, which also accepts an array so that "
                "later styles override earlier ones. Numbers are density-independent pixels, not CSS units. There "
                "is no cascade and almost no inheritance, apart from nested Text components passing their text "
                "style down, so each component is styled where it is used.",
            ),
            _q(
                "How is Flexbox in React Native different from Flexbox on the web?",
                "Every View is a flex container by default, and the defaults differ: flexDirection is column "
                "rather than row, alignContent is flex-start, and flexShrink is 0. The flex property takes a "
                "single number, so flex: 1 makes a view fill the space its parent has left. Layout is calculated "
                "by Yoga, a cross-platform layout engine written in C++, so the same style lays out the same on "
                "both platforms.",
            ),
            _q(
                "Why use FlatList instead of mapping an array inside a ScrollView?",
                "A ScrollView renders all of its children at once, which is fine for a short screen but slow and "
                "memory hungry for hundreds of rows. FlatList virtualises: it renders only the rows near the "
                "visible window and recycles the rest as you scroll. You give it data, a renderItem function and "
                "a keyExtractor, and it handles separators, pull to refresh and loading more at the end.",
                "What does SectionList add?",
            ),
            _q(
                "How do you handle touches and buttons?",
                "Pressable is the modern building block: it wraps any content and reports onPress, onLongPress and "
                "the pressed state, which you can use to change its style while it is held. Button is a simple "
                "platform-styled button with very few styling options. Text inputs use TextInput, which is usually "
                "controlled with value and onChangeText. There are no mouse hover events on a phone, so design for "
                "fingers.",
            ),
            _q(
                "How do you write code that differs between iOS and Android?",
                "Platform.OS tells you which platform the code is running on, and Platform.select picks a value "
                "from an object keyed by platform, which is handy inside styles. For larger differences you can "
                "write two files, such as Button.ios.tsx and Button.android.tsx, and import Button: the bundler "
                "picks the right one for each platform. Keep these differences small and at the edges of the app.",
            ),
            _q(
                "What is the New Architecture?",
                "The old architecture sent every call between JavaScript and native code as serialised messages "
                "over an asynchronous bridge. The New Architecture replaces it with JSI, a C++ interface that lets "
                "JavaScript hold references to native objects and call them directly, even synchronously. It "
                "includes Fabric, the new renderer, and Turbo Modules, native modules that load lazily. It has "
                "been the default for new projects since React Native 0.76.",
            ),
            _q(
                "What is Hermes, and why does React Native use it?",
                "Hermes is a JavaScript engine built for React Native and now its default. It compiles JavaScript "
                "to bytecode ahead of time, when the app is built, so the phone does not have to parse and compile "
                "the source at start-up. That gives faster launch times, less memory use and smaller apps than "
                "running a general browser engine, which matters most on low-end Android phones.",
            ),
            _q(
                "What is Expo, and when would you use it?",
                "Expo is a framework and set of tools around React Native, and the React Native team recommends "
                "starting new apps with a framework such as it. It gives you file-based routing with Expo Router, a "
                "large library of maintained native modules for the camera, notifications and so on, and cloud "
                "builds and updates. Development builds let you add your own native code, so ejecting is rarely "
                "needed any more.",
            ),
            _q(
                "How does navigation between screens work?",
                "React Native has no built-in router and no URL bar. Most apps use React Navigation or Expo "
                "Router, which is built on it. A stack navigator pushes and pops screens like a deck of cards, "
                "with the native back gesture, and tab and drawer navigators switch between sections. Parameters "
                "are passed to screens when navigating, and deep links map URLs onto screens.",
            ),
            _q(
                "How do you keep data on the device?",
                "AsyncStorage is a simple, asynchronous key-value store for small amounts of data such as settings, "
                "always storing strings, so objects go through JSON. For secrets such as tokens use secure storage "
                "backed by the iOS Keychain or the Android Keystore, never AsyncStorage. For larger structured data "
                "use SQLite or a database library. All of it is asynchronous, so reads happen in effects or event "
                "handlers.",
            ),
            _q(
                "Why is a React Native app slow, and what do you check first?",
                "The usual causes are too much rendering on the JavaScript thread, long lists without "
                "virtualisation, large images decoded at full size and heavy animations driven from JavaScript. "
                "Check that lists use FlatList with stable keys, that expensive components are memoised, and that "
                "animations run on the native or UI thread through the Animated API with useNativeDriver or "
                "Reanimated. Always measure on a real low-end device with a release build, not in the debugger.",
            ),
            _q(
                "How do you run and debug a React Native app while developing?",
                "Metro, the bundler, serves your JavaScript to an app running in a simulator, an emulator or a "
                "phone, and Fast Refresh reloads edited components while keeping their state. React Native "
                "DevTools gives you a console, breakpoints and the React component inspector. Native crashes and "
                "build problems are read in Xcode or Android Studio, because some bugs live below JavaScript.",
            ),
            _q(
                "When would you choose React Native over Flutter or fully native apps?",
                "React Native suits teams that already know React and TypeScript, apps that share logic with a "
                "React website, and apps that should use the platform's own controls. Flutter draws every pixel "
                "itself with its own engine and Dart, which gives identical looks everywhere. Fully native Swift "
                "and Kotlin cost two code bases but give the most direct access to new platform features and the "
                "most control over performance.",
            ),
        ),
    ),
)
