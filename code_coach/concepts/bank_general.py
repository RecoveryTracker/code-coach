"""Interview basics: the general questions any programming interview may ask, whatever the language."""

from __future__ import annotations

from code_coach.concepts import Topic, _q

_G = "Interview basics"

TOPICS = (
    Topic(
        id="json-data-formats",
        name="JSON & Data Formats",
        order=500,
        group=_G,
        blurb="What JSON is, what it cannot hold, and how it compares with XML, YAML and CSV.",
        questions=(
            _q(
                "What is a JSON file?",
                "It is a plain text file that stores data in JSON, short for JavaScript Object Notation. The text is built from objects in curly braces, arrays in square brackets, and a few simple values. It is not code, just a format, so any language can read and write it. That is why it is the usual way for programs to swap data: config files, saved settings and API responses are all commonly JSON.",
                "Why can a Python program read a file that came from JavaScript?",
            ),
            _q(
                "What are the six kinds of value JSON can hold?",
                "An object, an array, a string, a number, a boolean and null. Objects and arrays can hold other values, so you can nest them as deep as you like. Strings, numbers, true, false and null are the leaves. That is the whole list. There is no date, no set, no function, no undefined, and no way to point at another part of the document.",
            ),
            _q(
                "What is the difference between a JSON object and a JSON array?",
                "An object is a set of named values: curly braces holding key and value pairs, looked up by key. An array is an ordered list of values in square brackets, looked up by position. Use an object when each piece of data has a name, like a user with a name and an age, and an array when you have many of the same kind of thing, like a list of users.",
            ),
            _q(
                "What are the rules for keys in a JSON object?",
                "A key must be a string, and the string must be wrapped in double quotes. Single quotes are not allowed, and neither is a bare word like name: that is legal in a JavaScript object literal but not in JSON. Keys should be unique within one object. The spec does not forbid repeats, but parsers disagree about which copy wins, so repeating a key is asking for trouble.",
                "Why is {'a': 1} a JSON error even though it works as a JavaScript literal?",
            ),
            _q(
                "Can JSON have comments or trailing commas?",
                "No to both. The format has no comment syntax, and a comma after the last item in an object or array makes the whole file invalid. Strict parsers throw an error on either one. People who want annotated config often use a looser relative such as JSONC, JSON5 or YAML, but plain JSON stays strict so every parser reads it the same way.",
            ),
            _q(
                "How does JSON treat numbers?",
                "It has one number type written in decimal, with no split between integers and floats. Whether 3 and 3.0 are the same is up to the reader: JavaScript has only one number type anyway, while Python gives you an int for 3 and a float for 3.0. NaN and Infinity cannot be written, and the format has no hex. Very large integers can silently lose precision in a parser that uses doubles.",
                "What happens to JSON.stringify(NaN) in JavaScript?",
            ),
            _q(
                "What does it mean to parse and serialise JSON? What are the function names?",
                "Parsing turns JSON text into live objects in your program, and serialising turns live objects back into text. In Python, json.loads reads a string and json.dumps writes one, while json.load and json.dump work with files. In JavaScript, JSON.parse reads and JSON.stringify writes. A parse throws on invalid text, so wrap it in a try when the input is not yours.",
            ),
            _q(
                "Where do you run into JSON files in everyday development?",
                "Everywhere. package.json describes a Node project and its dependencies, tsconfig.json configures TypeScript, and editors such as VS Code keep their settings in JSON. Most web APIs return JSON, and browsers send it in request bodies. Databases such as PostgreSQL and MongoDB can store it too. If you work with web code you will read or write JSON every day.",
            ),
            _q(
                "How does JSON compare with XML, YAML and CSV?",
                "XML is verbose, with opening and closing tags, but it supports attributes, namespaces and mixed text, so it suits documents. YAML is easier on the eyes, with comments and indentation, but its whitespace rules and many implicit types bite people. CSV is flat rows and columns, perfect for a spreadsheet and bad for nested data. JSON sits in the middle: small, nested, and understood by every language.",
                "When would you pick CSV over JSON?",
            ),
            _q(
                "What is JSON Lines, and why would you use it?",
                "JSON Lines, also called NDJSON, puts one complete JSON value on each line of a file, usually an object, with no outer array. You can append a record by writing a line, and read the file one line at a time without loading it all. That makes it good for logs and big datasets, where a single giant array would have to be parsed whole before you could use any of it.",
            ),
            _q(
                "What is JSON Schema?",
                "It is a way to describe what valid JSON looks like, written as JSON itself. A schema says which keys are required, what type each value must be, which numbers are allowed, and so on. A validator library checks a document against it and lists what is wrong. APIs use it to reject bad requests early, and editors use it to autocomplete config files.",
            ),
            _q(
                "How do you put a date in JSON, since it has no date type?",
                "You store it as a string or a number and agree on the format. The common choice is an ISO 8601 string such as 2025-03-01T12:30:00Z, which sorts correctly and carries a time zone. A Unix timestamp number also works. The reader has to turn it back into a date object itself, because JSON.parse and json.loads leave it as plain text. Also, JSON text is normally UTF-8.",
                "Why does JSON.stringify on a Date give you a string and not a Date back from JSON.parse?",
            ),
        ),
    ),
    Topic(
        id="data-types",
        name="Data Types",
        order=510,
        group=_G,
        blurb="Primitives, floats, overflow, strings, truthiness, null and the typing spectrum.",
        questions=(
            _q(
                "What is the difference between primitive and reference types?",
                "A primitive is a single simple value, like a number, a boolean or a character, and variables holding one usually hold the value itself. A reference type is a bigger object, like an array or a class instance, and the variable holds a pointer to it. Copy a primitive and you get an independent value. Copy a reference and both names point at the same object, so a change through one shows up through the other.",
                "What happens when you pass an array to a function and the function pushes to it?",
            ),
            _q(
                "What is the difference between integers and floating-point numbers?",
                "An integer is an exact whole number. A float stores a number as a sign, a fraction and an exponent in a fixed number of bits, so it covers a huge range but only approximately. Integers are right for counts, indexes and money in cents. Floats are right for measurements. Dividing two integers can also behave differently by language: Python's / always gives a float, while C throws away the remainder.",
            ),
            _q(
                "Why does 0.1 + 0.2 not equal 0.3 in most languages?",
                "Floats are stored in binary, and 0.1 and 0.2 have no exact binary form, just as one third has no exact decimal form. Each is stored as the nearest representable value, and adding them gives 0.30000000000000004, a hair different from the stored 0.3. So never compare floats with ==. Compare with a small tolerance, or use integers or a decimal type when exactness matters, as with money.",
                "How would you store prices safely?",
            ),
            _q(
                "What is integer overflow, and how does Python differ?",
                "In C, Java and most compiled languages an integer has a fixed width, such as 32 bits, so there is a largest value. Add one more and it wraps around or, in C for signed types, is undefined behaviour. Python integers grow as needed and are limited only by memory, so a huge factorial just works. The price is that Python's integers are slower than raw machine integers.",
            ),
            _q(
                "What is the difference between a string and a character?",
                "A character is a single symbol, and a string is a sequence of them. Some languages have a separate character type: C and Java have char, and Rust has char. Python and JavaScript have no such type, so a character is just a string of length one. Strings are also immutable in Python, Java and JavaScript, so changing one really builds a new string.",
            ),
            _q(
                "What is the difference between Unicode and UTF-8?",
                "Unicode is the catalogue: it gives every character a number called a code point, such as U+0041 for A. UTF-8 is one way to store those numbers as bytes. It uses one byte for plain ASCII and up to four for others, so an emoji is four bytes but one character. This is why the length of a string in characters and in bytes can differ, and why you must say which encoding you are reading.",
                "Why can len on a string and the size of its bytes give different answers?",
            ),
            _q(
                "What is a boolean, and what is truthiness?",
                "A boolean is a value that is either true or false. Many languages also let other values stand in for one in an if, which is called truthiness. In Python, zero, an empty string, an empty list and None are falsy. JavaScript's falsy values are false, 0, an empty string, null, undefined and NaN, and notably an empty array is truthy there. Know your language's list before you rely on it.",
            ),
            _q(
                "What do null, None and undefined mean, and how do they differ?",
                "Each stands for the absence of a value. Python has None, Java and JavaScript have null, and JavaScript also has undefined, which means a variable was declared but never given a value, or a property is missing. Null is something you set on purpose to say there is nothing here. The classic bug is calling a method on one of them, which is the famous null pointer or cannot read property error.",
            ),
            _q(
                "What is the difference between static and dynamic typing?",
                "In a statically typed language, such as Java, C or TypeScript, each variable has a type known before the program runs, and a compiler rejects type mismatches. In a dynamically typed language, such as Python or JavaScript, types belong to the values, and mistakes show up only when that line runs. Static gives earlier errors and better tooling. Dynamic gives less ceremony and quicker prototyping.",
            ),
            _q(
                "What is the difference between strong and weak typing?",
                "It is about how freely the language converts between types behind your back. A strongly typed language is strict: Python raises an error when you add a number to a string. A weakly typed one quietly coerces, as JavaScript does when 1 + '2' becomes the string '12'. It is a separate axis from static versus dynamic: Python is dynamic and strong, while C is static and fairly weak.",
            ),
            _q(
                "What is type inference?",
                "It means the compiler works out a variable's type from the value you gave it, so you do not have to write it. In TypeScript, let n = 5 makes n a number. In Java you can write var, in C++ auto, and in Rust you often write nothing at all. The code is still statically typed, with all the checking, but with less typing from you. You add an explicit type when the inferred one is wrong or unclear.",
            ),
            _q(
                "What is the difference between type conversion and type coercion?",
                "Conversion is explicit: you ask for it, like int('5') in Python or Number('5') in JavaScript. Coercion is implicit: the language does it for you, as when JavaScript turns the 5 in '5' * 2 into a number, or '5' + 2 into the string '52'. Explicit conversions are easy to read and fail loudly. Implicit coercion is where most of JavaScript's famous surprises come from, which is why people prefer === over ==.",
            ),
        ),
    ),
    Topic(
        id="data-structures-big-o",
        name="Data Structures & Big-O",
        order=520,
        group=_G,
        blurb="Big-O, arrays versus lists, hash tables, trees, heaps and picking the right structure.",
        questions=(
            _q(
                "What does Big-O notation tell you?",
                "It describes how the running time, or memory use, of an algorithm grows as the input size n grows, ignoring constant factors. O(1) stays flat, O(log n) grows very slowly, O(n) grows in step with the input, and O(n squared) explodes when the input doubles. It is about the worst-case shape of the growth, not a stopwatch reading, so it lets you compare approaches before you write them.",
                "Is an O(n) algorithm always faster than an O(n squared) one on small inputs?",
            ),
            _q(
                "How do an array and a linked list differ?",
                "An array keeps its items side by side in memory, so reading item i is O(1) and the cache loves it, but inserting or deleting in the middle means shifting everything after it, which is O(n). A linked list chains nodes with pointers, so inserting after a node you already hold is O(1), but finding the i-th item means walking from the start. In practice arrays win most of the time.",
            ),
            _q(
                "How does a hash table work?",
                "It runs the key through a hash function to get a number, then uses that number to pick a slot in an array, so lookup, insert and delete are O(1) on average. Python's dict and set and JavaScript's Map and Set are hash tables. The cost is that it keeps no useful order for sorted access, and keys must be hashable, meaning they must not change while stored.",
                "What happens when two keys land in the same slot?",
            ),
            _q(
                "What is a hash collision and how is it handled?",
                "A collision is when two different keys hash to the same slot, which is unavoidable since there are more keys than slots. Chaining keeps a small list in each slot and searches it. Open addressing instead probes for the next free slot. Either way a good hash function and a table that resizes as it fills keep collisions rare. In the worst case, with terrible hashing, lookup degrades to O(n).",
            ),
            _q(
                "What is the difference between a stack and a queue?",
                "A stack is last in, first out: you push onto the top and pop from the top, like a pile of plates. A queue is first in, first out: you add at the back and remove from the front, like a line at a shop. Stacks power undo, recursion and depth-first search. Queues power task scheduling and breadth-first search. Both give O(1) adds and removes at their ends.",
            ),
            _q(
                "What is a binary search tree and why does balance matter?",
                "It is a tree where each node has at most two children, and everything in the left subtree is smaller than the node while everything on the right is larger. Searching halves the remaining tree at each step, so it is O(log n) when the tree is balanced. But insert the values in sorted order into a naive tree and it becomes a long chain, making search O(n). Balanced variants such as AVL and red-black trees prevent that.",
                "What does an in-order walk of a BST give you?",
            ),
            _q(
                "What is a heap and what is it used for?",
                "A binary heap is a tree, usually stored in an array, where each parent is no larger than its children (a min-heap) or no smaller (a max-heap). The smallest or largest item is always at the top, readable in O(1), and inserting or removing the top costs O(log n). It is the structure behind a priority queue, and it is how you find the k largest items or schedule the next most urgent job.",
            ),
            _q(
                "How can a graph be represented in code?",
                "There are two common ways. An adjacency list keeps, for each node, a list of its neighbours, using space proportional to nodes plus edges, so it suits sparse graphs and is the default choice. An adjacency matrix is an n by n grid where a cell says whether two nodes are linked. It answers is there an edge in O(1) but always costs n squared space. Edges can be directed or undirected, and weighted or not.",
            ),
            _q(
                "What is a set, and when do you reach for one?",
                "A set is a collection with no duplicates, built to answer is this item in here quickly. Usually it is a hash table holding only keys, so membership tests, adds and removes are O(1) on average. Reach for one to remove duplicates, to check whether you have already seen a value, or to do union, intersection and difference. Checking membership in a list is O(n), so swapping a list for a set is a classic speed-up.",
            ),
            _q(
                "Why is appending to a dynamic array amortised O(1)?",
                "A dynamic array, such as a Python list or a JavaScript array, has some spare capacity. Most appends just drop the item into a free slot, which is O(1). When it fills up, it allocates a bigger block, usually about double, and copies everything across, which is O(n). Since that expensive step happens rarely and the gap between copies keeps doubling, the average cost per append, spread over many appends, works out to a constant.",
            ),
            _q(
                "How do you choose which data structure to use?",
                "Start from the operations you will do most. Need fast lookup by key, use a hash map. Need to know whether something was seen, use a set. Need order and quick access by position, use an array. Need the smallest item repeatedly, use a heap. Need last in first out, use a stack, and first in first out, a queue. Need sorted order with fast search, use a balanced tree. Then check that the Big-O of those operations is acceptable.",
            ),
            _q(
                "What is the time versus space trade-off, and why are good sorts O(n log n)?",
                "Often you can buy speed with memory: a hash map or a cache uses extra space to avoid repeating work, while recomputing saves space but costs time. Sorting shows another limit. Comparison sorts like merge sort and heap sort take O(n log n), and no comparison sort can beat that in the general case, because n items have n factorial orderings and each comparison only halves the options. Simple sorts like bubble sort are O(n squared).",
                "Why does merge sort need extra memory when quicksort usually does not?",
            ),
        ),
    ),
    Topic(
        id="oop-basics",
        name="Object-Oriented Programming",
        order=530,
        group=_G,
        blurb="Classes, the four pillars, composition, interfaces, SOLID and when not to use OOP.",
        questions=(
            _q(
                "What is the difference between a class and an object?",
                "A class is the blueprint: it says what data a kind of thing holds and what it can do. An object is one actual thing built from that blueprint, with its own values. The class Dog describes names and a bark method. The objects rex and fido are two separate dogs, each with its own name. You write the class once and create as many objects, also called instances, as you need.",
            ),
            _q(
                "What is encapsulation?",
                "It means bundling data with the methods that work on it, and hiding the internals so the outside world can only use them through a controlled door. A bank account keeps its balance private and offers deposit and withdraw, and withdraw can refuse to go below zero. Because nobody else touches the balance directly, you can change how it is stored later without breaking the code that uses the class.",
                "How do Python and Java each mark something as private?",
            ),
            _q(
                "What is inheritance?",
                "It lets a class take on the fields and methods of another class and then add or change some. A Dog class can inherit from Animal and get eat and sleep for free, adding bark. It models an is-a relationship and reduces copying. The danger is deep hierarchies, where a change in a parent class ripples into every child, so use it sparingly and only when the is-a claim is really true.",
            ),
            _q(
                "What is polymorphism?",
                "It means one call can behave differently depending on the actual object it is called on. If Circle and Square each have an area method, then looping over a list of shapes and calling area on each just works, and each uses its own formula. The caller does not check types or write a chain of ifs. That keeps code open to new shapes: you add a class and nothing else changes.",
            ),
            _q(
                "What is abstraction?",
                "It means showing only what a user of a thing needs and hiding how it works. You call list.sort without knowing which sorting algorithm runs inside, and you press a car's pedal without thinking about the engine. In code it shows up as clean method names, interfaces and abstract classes. Good abstraction lets you swap the implementation behind it without touching code that depends on it.",
                "How is abstraction different from encapsulation?",
            ),
            _q(
                "What does composition over inheritance mean?",
                "It means building a class by holding other objects and delegating to them, a has-a relationship, instead of extending a parent class, an is-a relationship. A Car has an Engine, rather than being a kind of Engine. Composition is more flexible: you can swap the engine at runtime and you avoid a tangled hierarchy. Inheritance ties a child tightly to its parent, so it is the heavier commitment.",
            ),
            _q(
                "What is the difference between an interface and an abstract class?",
                "An interface is a pure contract: it lists the methods a class must provide and says nothing about how. An abstract class can do that too, but it can also hold fields and ready-made method bodies for subclasses to share, and it cannot be instantiated on its own. A class can usually implement many interfaces but extend only one class, so interfaces are the tool for adding capabilities.",
            ),
            _q(
                "What is the difference between overloading and overriding?",
                "Overloading is having several methods with the same name in one class but different parameter lists, and the compiler picks one by the arguments. Java and C++ allow it, while Python does not. Overriding is a subclass supplying its own version of a method it inherited, with the same signature, and the version that runs depends on the real type of the object at runtime. Overloading is chosen at compile time, overriding at runtime.",
            ),
            _q(
                "What is SOLID, briefly?",
                "It is five design guidelines. Single responsibility: a class should have one reason to change. Open and closed: add new behaviour by extending rather than editing working code. Liskov substitution: a subclass must be usable anywhere its parent is. Interface segregation: prefer small focused interfaces over one huge one. Dependency inversion: depend on abstractions, not on concrete classes. They are guidelines for readable code, not laws.",
            ),
            _q(
                "What is the difference between static and instance members?",
                "An instance member belongs to one object, so each object has its own copy of the field, and a method runs on a particular object through this or self. A static member belongs to the class itself and exists once, shared by all instances, and can be called without creating any object. Math.max in Java is static. A counter of how many objects were ever created is a typical static field.",
            ),
            _q(
                "What is a constructor?",
                "It is the special method that runs when you create an object and sets it up, giving its fields their starting values. In Java and C++ it carries the class's name, in Python it is __init__, and in JavaScript it is constructor. A good one leaves the object in a valid state, so nobody can hold a half-built thing. A class can often offer several constructors, or static factory methods with clearer names.",
                "What happens if you do not write one?",
            ),
            _q(
                "When would you not use object-oriented programming?",
                "When the problem is just data going in and data coming out, a few plain functions are shorter and clearer than a pile of classes. Small scripts, data pipelines and maths-heavy code are like that. OOP also gets awkward when you wrap everything in a class out of habit, or build deep hierarchies to share a few lines. Modern code often mixes styles: plain functions and data, with a class only where state and behaviour really belong together.",
            ),
        ),
    ),
    Topic(
        id="git-version-control",
        name="Git & Version Control",
        order=540,
        group=_G,
        blurb="Commits, branches, merge versus rebase, conflicts, remotes and clean history.",
        questions=(
            _q(
                "What is Git, and why do teams use it?",
                "Git is a version control system: it records the history of a project as a series of snapshots, so you can see what changed, who changed it, and go back to any earlier state. It is distributed, which means every developer has the whole history on their own machine and can work offline. Teams use it so many people can change the same code at once, on separate branches, and combine the work later.",
                "How is Git different from GitHub?",
            ),
            _q(
                "What is a commit?",
                "A commit is a saved snapshot of the project at one moment, with a message from the author, a timestamp and a pointer to the commit that came before it. Each has a unique hash that names it. Commits chain together into the history. Git stores them on your own machine until you push, so you can commit often, in small logical steps, and rewrite them locally before sharing.",
            ),
            _q(
                "What is a branch, and why make one?",
                "A branch is a movable label pointing at a commit, so making one is nearly free. When you commit on a branch, the label moves forward with you. You make a branch for each feature or fix so your half-finished work does not break the main line, and others can do the same in parallel. When the work is ready, you merge the branch back, usually through a pull request.",
            ),
            _q(
                "What is the difference between merge and rebase?",
                "Both bring one branch's changes into another. Merge ties the two histories together with a merge commit, keeping exactly what happened, so history shows the branching. Rebase replays your commits one by one on top of the other branch's tip, which gives a straight line and a tidier history, but it rewrites your commits into new ones. The rule: never rebase commits that others have already pulled.",
                "Why is rebasing a shared branch dangerous?",
            ),
            _q(
                "What is a merge conflict and how do you resolve it?",
                "It happens when two branches changed the same lines, or one deleted a file the other edited, and Git cannot decide which to keep. It stops and marks the file with conflict markers: your version, then the other version, between lines of angle brackets and equals signs. You open the file, choose or combine the right code, delete the markers, stage the file, and finish the merge with a commit. Then run the tests.",
            ),
            _q(
                "What is a pull request?",
                "It is a request, made on a hosting site like GitHub or GitLab, to merge your branch into another one, usually main. It shows the diff, lets teammates comment line by line, and runs automated tests, so the change is reviewed before it lands. It is a team workflow feature built around Git, not part of Git itself. A good one is small, has a clear description, and does one thing.",
            ),
            _q(
                "What is the difference between git fetch and git pull?",
                "Fetch downloads new commits from the remote and updates your remote-tracking branches, like origin/main, without touching your own branch or working files. It is always safe. Pull is fetch followed by a merge, or a rebase if configured, into your current branch, so it can change your files and cause conflicts. Fetching first lets you look at what is coming before deciding how to combine it.",
            ),
            _q(
                "What is the staging area?",
                "It is the middle step between your working files and a commit. You edit files, then git add moves chosen changes into the staging area, also called the index, and git commit saves exactly what is staged. That lets you commit only part of your work: fix two unrelated things, then stage and commit them as two separate, clear commits. git status shows what is staged and what is not.",
            ),
            _q(
                "What is a .gitignore file for?",
                "It lists file patterns that Git should not track, such as node_modules, build output, virtual environments, log files and local config with secrets. Keeping those out stops the repo from bloating and stops machine-specific files and passwords from being shared. Note it only affects files not yet tracked: if you already committed a file, you must remove it from tracking with git rm --cached first.",
            ),
            _q(
                "What is the difference between git reset and git revert?",
                "Reset moves the branch pointer back to an earlier commit, erasing later commits from that branch's history, so it rewrites history and is only safe on work you have not shared. Revert makes a new commit that undoes the changes of an earlier commit, leaving the history intact, so it is the safe way to undo something already pushed. Reset to rewind your own local mess, revert to fix a shared branch.",
                "What does git reset --hard do to your uncommitted work?",
            ),
            _q(
                "What is a remote, and what is origin?",
                "A remote is another copy of the repository on a server, such as on GitHub, that you push to and pull from. Origin is just the default name Git gives the remote you cloned from; the name is a convention, not magic. git remote -v lists them. You can have several remotes, for example origin for your fork and upstream for the original project, and push and fetch each by name.",
            ),
            _q(
                "What makes a good commit message?",
                "A short first line, around fifty characters, in the imperative mood, like Fix login redirect, that says what the commit does. If more is needed, leave a blank line and then explain why the change was made, since the diff already shows what. Each commit should do one thing. Months later, someone running git log or git blame should understand the reason without having to ask you.",
            ),
        ),
    ),
    Topic(
        id="databases-general",
        name="Databases in Interviews",
        order=550,
        group=_G,
        blurb="SQL versus NoSQL, keys, indexes, ACID, joins, N+1, injection and ORMs.",
        questions=(
            _q(
                "What is the difference between SQL and NoSQL databases?",
                "SQL databases, like PostgreSQL and MySQL, store data in tables with a fixed schema and are queried with SQL, and they are strong on relationships and transactions. NoSQL is a loose label for others: document stores like MongoDB hold JSON-like records, key-value stores like Redis hold simple pairs, and so on. They usually trade rigid structure and joins for flexible schemas and easier scaling out. Pick by the shape of your data and queries.",
                "Is NoSQL always faster?",
            ),
            _q(
                "What are primary keys and foreign keys?",
                "A primary key is a column, or set of columns, whose value uniquely identifies each row in a table, and it can never be null. A foreign key is a column in one table that holds the primary key of a row in another, which links them. An orders table has a customer_id foreign key pointing at customers. The database can enforce it, so you cannot create an order for a customer who does not exist.",
            ),
            _q(
                "What is normalisation?",
                "It is organising tables so each fact is stored exactly once. Instead of repeating a customer's name and address on every order row, you keep customers in their own table and have orders point to it with a key. That prevents update anomalies, where you fix the address in one row and forget another, and saves space. The cost is that reading related data needs joins across more tables.",
            ),
            _q(
                "What is a database index and what does it cost?",
                "An index is a separate sorted structure, usually a B-tree, that lets the database find rows by a column without scanning the whole table, like a book's index. It turns a lookup from O(n) into roughly O(log n). The cost is extra disk space and slower writes, since every insert, update or delete must also update the index. So index the columns you filter and join on often, not everything.",
                "Why might the database ignore your index?",
            ),
            _q(
                "What does ACID stand for?",
                "Atomicity: a transaction happens completely or not at all. Consistency: it takes the database from one valid state to another, respecting the rules. Isolation: transactions running at the same time do not see each other's half-finished work. Durability: once committed, the data survives a crash. These are the guarantees traditional relational databases give, and they are why you can trust one with money.",
            ),
            _q(
                "What is a database transaction?",
                "It is a group of operations treated as one unit: either every step succeeds and you commit, or something fails and you roll back, leaving no trace. The classic example is moving money: subtract from one account and add to another. If the server dies between the two steps, a transaction guarantees you do not end up with money that vanished or appeared from nowhere.",
            ),
            _q(
                "What are the main kinds of SQL JOIN?",
                "An inner join returns only rows that have a match in both tables. A left join returns every row from the left table, and fills the right side's columns with NULL where nothing matched. A right join is the mirror image. A full outer join keeps unmatched rows from both sides. A cross join pairs every row with every row. Left join is the one to reach for when you want all customers, even those with no orders.",
                "How would you list customers who have never placed an order?",
            ),
            _q(
                "What is the N+1 query problem in database code?",
                "It is when code runs one query to fetch a list of N items, then runs one more query for each item to fetch something related, so N+1 round trips in total. Loading 100 posts and then asking for each author separately is 101 queries. It looks fine on small data and becomes slow in production. The fix is to fetch it all in one query with a join, or in two with an IN clause.",
            ),
            _q(
                "What is SQL injection and how do you prevent it?",
                "It is an attack where user input is pasted into a SQL string and changes what the query means, for example typing ' OR '1'='1 into a login box so the check always passes. The defence is parameterised queries, also called prepared statements: you send the SQL with placeholders and pass the values separately, so the database treats them strictly as data and never as code. Never build queries by concatenating strings.",
            ),
            _q(
                "What is an ORM, and what are its pros and cons?",
                "An object-relational mapper, like SQLAlchemy, Hibernate or Prisma, lets you work with database rows as objects in your own language and writes the SQL for you. It saves boilerplate, helps prevent injection and makes switching databases easier. The downsides are that it can hide inefficient queries, such as the N+1 problem, and complex reports are sometimes easier in raw SQL. Good developers use both and know what SQL the ORM produces.",
            ),
            _q(
                "When would you denormalise a database?",
                "When reads matter far more than writes and the joins have become too slow. Denormalising means deliberately storing a fact in more than one place, such as keeping a precomputed order total or a copy of the author's name on each post. Reads get faster because fewer joins are needed, but now you must keep the copies in step on every write, or they drift apart. Do it only after measuring a real problem.",
            ),
            _q(
                "What is the CAP theorem, in one breath?",
                "When a distributed database is split by a network failure, it can keep either consistency, meaning every read sees the latest write, or availability, meaning every request gets an answer, but not both. Partitions will happen, so the real choice is between them. A system that picks consistency may refuse some requests during a split, and one that picks availability may return slightly stale data.",
                "Where would a bank and a social media feed each land?",
            ),
        ),
    ),
    Topic(
        id="behavioural",
        name="Talking About Your Work",
        order=560,
        group=_G,
        blurb="Behavioural questions and how to answer them: STAR, stories, weaknesses and your own questions.",
        questions=(
            _q(
                "How do you answer Tell me about yourself?",
                "Keep it to about a minute and shape it as present, past, future. Say what you do or study now, the one or two experiences that got you here with a concrete result, and why this role is the next step. Do not recite your whole life or your resume line by line. It is a pitch, not a confession: finish by connecting your story to what the company does, so the interviewer knows where to take the conversation next.",
                "What should you leave out of it?",
            ),
            _q(
                "What is the STAR method?",
                "It is a structure for behavioural answers: Situation, Task, Action, Result. Set the scene in a sentence or two, say what you were responsible for, explain what you personally did, and finish with the outcome, ideally with a number or a lesson. Spend most of the time on the action, and say I rather than we, since the interviewer is evaluating you. Practise three or four stories that can answer many different questions.",
            ),
            _q(
                "Can you tell me about a bug you were proud of fixing?",
                "Pick a bug that was hard to find, not just hard to fix, and walk through your method: how you reproduced it, how you narrowed it down with logs, a debugger or bisecting commits, what the root cause turned out to be, and how you made sure it could not come back, perhaps with a test. Interviewers want to see a calm, systematic process, so name the dead ends too. End with what it taught you.",
            ),
            _q(
                "Can you tell me about a time you disagreed with a teammate?",
                "Choose a real technical disagreement and show that you handled it professionally. Explain what each side wanted and why, how you listened to their reasoning, and how you settled it, with data, a quick prototype, or by deferring to someone with more context. Whether you won matters less than the respect and the result. Never badmouth the other person, and if you were wrong, say so, because that shows maturity.",
            ),
            _q(
                "Can you tell me about a project you are proud of?",
                "Pick one you can speak about in depth, and cover the problem it solved, why you chose the approach, the hardest part, and the outcome. Be clear about your own contribution if it was a team effort. Mention a real trade-off you made, such as speed against simplicity, because that shows judgement. Be ready for follow-ups on any detail, so only claim what you built and understand. A personal project is fine if it is solid.",
            ),
            _q(
                "What is your biggest weakness?",
                "Name a real, minor weakness, not a fake one like I work too hard, and show you are doing something about it. For example: I used to dive into code before clarifying requirements, so now I write down my understanding and confirm it first. The structure is the weakness, the effect it had, and the concrete steps you took, with some evidence of progress. Avoid anything that is central to the job.",
            ),
            _q(
                "Why do you want to work at this company?",
                "Be specific, because generic praise is easy to spot. Do your homework beforehand: know what the product does, something about its technology or recent news, and what the team is working on. Then link it to your interests and skills, such as I like building tools for developers and your open-source work is why I applied. Honest enthusiasm backed by facts is far more convincing than flattery.",
            ),
            _q(
                "What do you do when you are stuck on a problem?",
                "Describe a process rather than just persistence. Re-read the problem and error message carefully, shrink the example until it is minimal, form a hypothesis and test it, and use logs or a debugger instead of guessing. Search the docs and issue tracker. If you have made no progress after a set time, such as thirty minutes, ask a teammate, bringing what you have already tried. Knowing when to ask is a strength, not a weakness.",
                "How long is too long to struggle alone?",
            ),
            _q(
                "How do you learn a new programming language or technology?",
                "Give a method with an example. Read the official tutorial for the overview, then build something small but real, because you only learn by writing code and hitting errors. Map concepts you already know onto the new language, noting what is different, and read other people's code and the standard library. Mention a time you actually did it, like picking up TypeScript or SQL for a project, and how quickly you became useful.",
            ),
            _q(
                "How would you explain what your code does to a non-programmer?",
                "Use an everyday analogy and skip the jargon. A database is a filing cabinet with an index, an API is a waiter carrying orders between the kitchen and the diners, and a cache is keeping a frequently used book on your desk instead of in the library. Start with what it is for and who benefits, then a simple picture of how, and check whether they follow. The interviewer is testing your communication, not your knowledge.",
            ),
            _q(
                "Can you tell me about a mistake you made at work or in a project?",
                "Pick a real mistake with real consequences, but not a disaster, and own it plainly without blaming anyone or excusing it. Explain what happened, how you noticed, what you did to fix it quickly, and what you changed so it would not repeat, such as adding a test, a checklist or a review step. The interviewer is looking for honesty, accountability and learning. A story with no mistake in it sounds like you are hiding something.",
            ),
            _q(
                "What questions should you ask the interviewer at the end?",
                "Always have some ready, since having none suggests low interest. Good ones are about the work: what does a typical week look like, what is the team working on now, how do you handle code review and testing, how do new hires get started, and what does success look like in the first six months. You can ask what they enjoy about working there. Avoid asking about pay or holiday in a first technical round.",
            ),
        ),
    ),
)
