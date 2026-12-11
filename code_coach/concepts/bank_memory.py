"""Memory: how programs get, use and give back memory - by hand in C, by ownership in C++ and Rust, by a collector elsewhere."""
from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="c-memory-basics",
        name="Memory Management in C",
        blurb="Bytes and addresses, the stack and the heap, malloc and free, and the bugs that come from getting it wrong.",
        order=600,
        group="Memory",
        questions=(
            _q(
                "When you write int x = 5; what actually exists in memory?",
                "The compiler sets aside a few bytes, usually four, at some "
                "address, and writes the value 5 into them. The name x is only "
                "a label that exists while you compile; at run time there is just "
                "that address, and memory is just a long row of bytes numbered by address. Writing &x gives you the address, and writing to x "
                "changes the bytes stored there.",
                "How would you print the address of x?",
            ),
            _q(
                "What does sizeof tell you, and why do you use it instead of a number?",
                "It gives the number of bytes a type or a variable takes, as a "
                "size_t. You use it because sizes differ between machines: an "
                "int is usually four bytes but the standard only promises a "
                "minimum. Writing malloc(n * sizeof(int)) stays correct "
                "everywhere, while a hard-coded 4 quietly breaks the day the "
                "type changes.",
            ),
            _q(
                "What is the stack, and what lives on it?",
                "The stack is the region of memory used for function calls. "
                "Each call gets a block, called a frame, holding its local "
                "variables, its parameters and where to return to. Calling "
                "pushes a frame and returning pops it, so allocation is just "
                "moving one pointer and is very fast. The size is limited, "
                "often a few megabytes, and you never free anything on it "
                "yourself.",
            ),
            _q(
                "Why is it a bug to return the address of a local variable?",
                "The local lives in the function's stack frame, and that frame "
                "is gone the moment the function returns. The next call reuses "
                "the same bytes for something else, so the pointer you handed "
                "back points at junk. Using it is undefined behaviour: it may "
                "seem to work in a small test and then fail later. Return the "
                "value itself, or memory from malloc, or fill a buffer the "
                "caller gave you.",
                "What are three safe ways to get a result out of a function?",
            ),
            _q(
                "What is the heap, and when do you need it?",
                "The heap is a pool of memory you ask for explicitly while the "
                "program runs, and it stays yours until you give it back. You "
                "need it when the size is not known until run time, or when "
                "the data must outlive the function that made it. It is "
                "slower than the stack and nobody cleans it up for you, which "
                "is why every request must be matched by a release.",
            ),
            _q(
                "What does malloc do and what does it return?",
                "malloc(n) asks for n bytes from the heap and returns a "
                "void pointer to the first one, which you assign to the right "
                "pointer type. The bytes are not cleared, so they hold "
                "whatever was there before. If it cannot find the space it "
                "returns NULL instead, so always check for NULL before using it, since writing through NULL is undefined behaviour. A typical call is int *p = "
                "malloc(10 * sizeof *p); which gives room for ten ints.",
            ),
            _q(
                "What does free do, and why must you call it?",
                "free(p) hands a block you got from malloc back to the "
                "allocator so it can be reused. Without it the program keeps "
                "claiming memory it no longer needs, so a long-running program "
                "slowly grows and may be killed. You pass free exactly the "
                "pointer malloc returned, not a pointer into the middle of the "
                "block. Freeing NULL is allowed and does nothing, but freeing the same block twice is undefined behaviour and corrupts the allocator.",
            ),
            _q(
                "What is a memory leak in C?",
                "A leak is heap memory you allocated and can no longer free, "
                "because every pointer to it is gone. A common cause is "
                "overwriting the only pointer, or returning early from a "
                "function before the free. The program still runs, but each "
                "pass through the leaky code uses a little more memory, and "
                "a server that runs for weeks eventually runs out.",
                "How can you spot one while the program runs?",
            ),
            _q(
                "What is a dangling pointer, and what is use after free?",
                "A dangling pointer still holds an address whose memory is "
                "no longer yours, for example after free(p) or after the stack "
                "frame it pointed into has ended. Reading or writing through "
                "it is use after free, which is undefined behaviour. It may "
                "appear to work because the bytes are still there, then break "
                "once the allocator reuses them. A good habit is to set the "
                "pointer to NULL right after freeing it.",
            ),
            _q(
                "What is the difference between malloc and calloc?",
                "malloc(n) gives you n bytes that are uninitialised garbage. "
                "calloc(count, size) gives you count items of that size with "
                "every byte set to zero, and it also checks that count times "
                "size does not overflow. Use calloc when you want a "
                "zero-filled array, such as counters. Zero bytes mean 0 for "
                "integers, but only on common machines do they mean 0.0 for "
                "floating point or NULL for pointers.",
            ),
            _q(
                "How does realloc work, and why do you not assign its result straight back to the old pointer?",
                "realloc(p, n) tries to resize a block, and it may move it to "
                "a new place, copying the contents and freeing the old one. "
                "If it fails it returns NULL but leaves the old block valid. "
                "So writing p = realloc(p, n) loses your only pointer when it "
                "fails, and that is a leak. Store the result in a temporary, "
                "check it for NULL, and only then assign it to p.",
                "After a successful realloc, which pointers are now invalid?",
            ),
            _q(
                "What does it mean that an array decays to a pointer?",
                "In most expressions, an array's name turns into a pointer to "
                "its first element, so passing an array to a function really "
                "passes just an address. The function cannot tell how long it "
                "was, and sizeof inside it gives the pointer size, not the "
                "array size. That is why C functions take a separate length "
                "argument, and it is the root of many out-of-bounds bugs.",
            ),
            _q(
                "Why does a C string need one more byte than its visible length?",
                "A C string is an array of chars that ends with a zero byte "
                "called the terminator, which is how functions like strlen "
                "and printf know where it stops. The word hello has five "
                "letters but needs six bytes. If you forget the extra byte, "
                "strcpy writes past the end of your buffer, and anything "
                "reading the string runs on into whatever bytes follow.",
            ),
            _q(
                "What is a buffer overflow and why is it dangerous?",
                "It is writing past the end of an array or allocated block, "
                "for example copying a long string into a small buffer. The "
                "extra bytes land on neighbouring data, which can corrupt "
                "variables, crash the program, or on the stack overwrite the "
                "return address so an attacker chooses what runs next. C does "
                "no bounds checking, so you prevent it by tracking sizes and "
                "using bounded calls like snprintf.",
                "Why is gets considered impossible to use safely?",
            ),
            _q(
                "Which tools help find memory bugs, and what do they catch?",
                "Valgrind runs your program on a virtual CPU and reports "
                "invalid reads and writes, use of uninitialised values and "
                "leaks, with no recompile but a big slowdown. AddressSanitizer "
                "is built in with -fsanitize=address, is much faster, and "
                "catches overflows, use after free and double frees at the "
                "moment they happen. Run your tests under one of them "
                "routinely, because these bugs often do not crash by themselves.",
            ),
            _q(
                "Who is responsible for freeing a pointer, and how do you keep that clear?",
                "C does not track it, so the rule is a convention you write "
                "down: exactly one piece of code owns each block and must free "
                "it, while others only borrow the pointer. Say it in the "
                "function name and comment, such as create and destroy pairs, "
                "or note that a function takes ownership. Most leaks and "
                "double frees come from two places both assuming the other "
                "one would do the freeing.",
            ),
        ),
    ),
    Topic(
        id="cpp-memory",
        name="Memory in C++: RAII & Smart Pointers",
        blurb="How C++ ties memory to object lifetime so that cleanup happens by itself, from destructors to unique_ptr.",
        order=610,
        group="Memory",
        questions=(
            _q(
                "How do new and delete differ from malloc and free?",
                "new allocates memory and then runs the constructor, so you "
                "get a built object, while malloc gives only raw bytes. "
                "delete runs the destructor and then releases the memory, "
                "while free just releases it. new throws an exception when it "
                "fails instead of returning NULL, and it knows the type so you "
                "need no sizeof. Never mix the families: memory from new must "
                "go to delete, and from new[] to delete[].",
                "What happens if you free memory that came from new?",
            ),
            _q(
                "How does RAII stop leaks even when an exception is thrown?",
                "You wrap each resource in an object whose constructor "
                "acquires it and whose destructor releases it. When the "
                "object goes out of scope, the destructor runs, whether the "
                "function returned normally, returned early, or was unwound by "
                "an exception. So cleanup is no longer a line you must "
                "remember to write on every path; it is guaranteed by the "
                "language. It works for files, locks and sockets, not just memory.",
            ),
            _q(
                "What does a destructor do, and when does it run?",
                "A destructor is a special function, named with a tilde, that "
                "cleans up an object. It runs automatically when a stack "
                "object leaves its scope, when delete is called on a heap "
                "object, and when the object that contains it is destroyed. "
                "Members are destroyed after the destructor body, in reverse "
                "order of their declaration. If a base class is used through "
                "a base pointer, its destructor must be virtual.",
            ),
            _q(
                "What is std::unique_ptr and what makes it cheap?",
                "It is a smart pointer that owns one heap object and deletes "
                "it in its destructor, so there is exactly one owner at a "
                "time. It cannot be copied, only moved, which transfers "
                "ownership. It is the size of a plain pointer and has no "
                "counting, so it costs essentially nothing over a raw "
                "pointer. It should be your default whenever you need a "
                "single owner on the heap.",
            ),
            _q(
                "How does std::shared_ptr work, and what does reference counting cost?",
                "Several shared_ptrs can own one object. They share a control "
                "block that holds a count of owners, and each copy adds one "
                "while each destruction subtracts one. When the count reaches "
                "zero the object is deleted. The cost is a second allocation "
                "for the block, a pointer twice the size, and atomic "
                "increments so it is safe across threads, which is slower "
                "than unique_ptr.",
                "Is the object itself thread safe if the count is?",
            ),
            _q(
                "What problem does weak_ptr solve?",
                "Two objects that hold shared_ptrs to each other keep each "
                "other's count above zero forever, so neither is ever freed: "
                "a cycle leak. A weak_ptr watches an object without owning "
                "it and does not add to the count. To use it you call lock, "
                "which gives a shared_ptr if the object is still alive or an "
                "empty one if it is gone. Use it for back-pointers and caches.",
            ),
            _q(
                "Why prefer make_unique and make_shared over writing new yourself?",
                "They build the object and the smart pointer in one step, so "
                "there is no bare new in your code to leak. Before C++17, a "
                "call like f(shared_ptr<T>(new T), g()) could leak if g threw "
                "between the allocation and the wrapping. make_shared also "
                "allocates the object and its control block together, which "
                "is one allocation instead of two and a little faster.",
            ),
            _q(
                "Why are raw owning pointers discouraged in modern C++?",
                "A raw pointer does not say who must delete it, and every "
                "early return, exception or reassignment is a chance to leak "
                "or delete twice. A smart pointer makes ownership part of the "
                "type, and cleanup automatic. Raw pointers are still fine "
                "when they only observe something someone else owns, so the "
                "guideline is not to ban them, but to never let a raw pointer "
                "be the owner.",
            ),
            _q(
                "Why are objects on the stack the preferred way to hold things in C++?",
                "A local object is created when the scope is entered and "
                "destroyed automatically at its end, with no allocation call, "
                "no pointer and nothing to forget. It is also faster, since "
                "the stack is just a pointer move and the memory is hot in "
                "the cache. Reach for the heap only when the lifetime must "
                "outlive the scope, the size is only known at run time, or "
                "the object is too large for the stack.",
            ),
            _q(
                "How does std::vector manage its memory so you never call new yourself?",
                "A vector owns a heap buffer and keeps track of how much is "
                "used. When you push beyond its room, it allocates a bigger "
                "buffer, moves the elements across and releases the old one. "
                "Its destructor destroys every element and frees the "
                "buffer, so a vector in a local variable cleans up after "
                "itself. Copying it makes a deep copy of the elements, which "
                "is why passing by const reference is the usual habit.",
            ),
            _q(
                "What is move semantics in a sentence, and why does it save memory work?",
                "Instead of copying a big object's contents, a move steals "
                "its internals, such as the pointer to its buffer, and leaves "
                "the source empty but valid. Moving a vector of a million "
                "items copies three pointers rather than a million elements. "
                "That is what makes returning large objects from functions "
                "and storing unique_ptrs in containers cheap.",
            ),
            _q(
                "What are the rules of zero, three and five?",
                "If your class needs a custom destructor, copy constructor "
                "or copy assignment, it probably needs all three, because "
                "the need means it owns something by hand. In modern C++ add "
                "the move constructor and move assignment, making five. The "
                "rule of zero is better still: hold resources in members "
                "such as vector and unique_ptr, write none of these, and "
                "let the compiler generate correct ones.",
            ),
        ),
    ),
    Topic(
        id="managed-memory",
        name="Garbage Collection & Managed Memory",
        blurb="How collectors find and free memory for you, how Python, JavaScript, Java and Go differ, and where Rust fits.",
        order=620,
        group="Memory",
        questions=(
            _q(
                "What does a garbage collector actually do?",
                "It automatically finds objects the program can never use "
                "again and gives their memory back, so you never write free. "
                "It runs now and then while the program runs, decides what is "
                "dead, and reclaims it, sometimes also moving live objects "
                "together to cut fragmentation. The price is extra CPU "
                "time, some memory overhead, and less control over exactly "
                "when cleanup happens.",
            ),
            _q(
                "How does a collector decide an object is garbage?",
                "By reachability. It starts from the roots, which are things "
                "like the global variables, the local variables on every "
                "stack and the registers, and follows every reference from "
                "them to find everything that can still be reached. "
                "Anything it cannot reach can never be used again, so it "
                "is garbage even if other dead objects point at it.",
                "Why does that handle cycles without trouble?",
            ),
            _q(
                "How does mark-and-sweep work?",
                "In the mark phase the collector walks from the roots and "
                "flags every object it can reach as alive. In the sweep "
                "phase it scans the whole heap and frees every object that "
                "was not flagged. Its cost grows with the heap, and a naive "
                "version must pause the program while it works, which is why "
                "real collectors add tricks such as running in parts or "
                "alongside the program.",
            ),
            _q(
                "What is a generational garbage collector?",
                "It relies on the observation that most objects die young, "
                "like temporary values inside a loop. New objects go into a "
                "small young area that is collected often and quickly, and "
                "only survivors are promoted to an older area that is "
                "collected rarely. Because most work happens on the small "
                "area with few survivors, pauses are shorter and total "
                "throughput is better. Java, .NET, V8 and CPython all use "
                "the idea.",
            ),
            _q(
                "How does Python free memory: reference counting and the cycle collector?",
                "Every object keeps a count of references to it. When a name "
                "stops pointing at it and the count hits zero, CPython frees "
                "it immediately and predictably. Counts cannot free a cycle "
                "such as two objects pointing at each other, so a separate "
                "generational cycle collector runs occasionally, finds "
                "groups unreachable from outside and frees them.",
                "Why does that make Python's cleanup timing different from Java's?",
            ),
            _q(
                "Does del free memory in Python?",
                "Not directly. The statement removes a name or a container "
                "entry, which lowers that object's reference count by one. "
                "Only if that was the last reference does the count reach "
                "zero and the object get freed right then. If something "
                "else still refers to it, nothing happens to the object. "
                "Even a freed block often stays with Python's allocator for "
                "reuse rather than going back to the operating system.",
            ),
            _q(
                "How can a JavaScript program leak memory when it has a garbage collector?",
                "The collector only frees what is unreachable, so a leak is "
                "something you keep reachable by accident. Typical causes are "
                "a global variable or cache that only grows, an event "
                "listener added and never removed, a timer that keeps "
                "running, and a closure that captures a large object it no "
                "longer needs. The fix is to drop the reference, remove the "
                "listener, or use a WeakMap.",
                "Which DevTools view shows what is holding an object?",
            ),
            _q(
                "What is a stop-the-world pause?",
                "It is a moment when the collector freezes every program "
                "thread so the object graph cannot change while it inspects "
                "it. The program just stops responding for that moment, which "
                "hurts games, UI animation and low-latency servers. Modern "
                "collectors shorten pauses by being generational, working "
                "incrementally, or doing most of the marking concurrently "
                "with the program, leaving only short pauses.",
            ),
            _q(
                "How does Rust manage memory without a garbage collector?",
                "Through ownership, checked at compile time. Every value has "
                "one owner, and when the owner goes out of scope the value is "
                "dropped and its memory freed, at a point the compiler knows "
                "in advance. Moving a value transfers ownership, and "
                "references borrow it under rules the borrow checker "
                "enforces: many readers or one writer, never outliving the "
                "owner. So you get no leaks from forgetting, no dangling "
                "pointers and no run-time collector.",
                "What gives up flexibility in return for this safety?",
            ),
            _q(
                "Which common languages use a tracing collector?",
                "Java and C# run on virtual machines with sophisticated "
                "generational collectors, and Go has a concurrent "
                "mark-and-sweep collector tuned for short pauses. "
                "JavaScript engines such as V8 are also tracing and "
                "generational. In all of them you allocate with new or a "
                "literal and never free, and the runtime figures out what is "
                "dead. Python is the odd one out, because it adds "
                "reference counting underneath.",
            ),
            _q(
                "What counts as a memory leak in a garbage-collected language?",
                "Objects the program no longer needs but still holds a "
                "reference to, so the collector is not allowed to free "
                "them. Memory use then rises without limit even though "
                "nothing is truly lost, as with a map you keep adding to or "
                "a list of callbacks never cleared. Unlike C, the cause is "
                "never a forgotten free but a forgotten reference, and you "
                "find it with a heap snapshot comparison.",
            ),
            _q(
                "When should you still care about memory in a garbage-collected language?",
                "When the data is big or long-lived, or when pauses matter. "
                "Watch for caches without a size limit, listeners and "
                "subscriptions that are never removed, huge arrays loaded "
                "whole when streaming would do, and creating millions of "
                "short-lived objects in a hot loop. Measure first with a "
                "profiler or heap snapshot, rather than guessing, and "
                "otherwise trust the collector and write clear code.",
            ),
        ),
    ),
)
