What happens when reading and understanding the code takes orders of magnitude longer than producing it? Human attention cannot scale with generated output. Our engineering practices need to catch up.

I recently gave a fresh AI coding agent a set of requirements and an existing implementation to learn from. It had no project conversation history. I told it to go.

The task was to build a system that lets applications group edits, undo them, and redo them consistently, even when those edits affect connected pieces of data. Undoing a change has to restore the relationships between those pieces as well as their individual values.

About two and a half hours after the go-ahead, it reached a working result that passed 215 tests across three Python versions, with separate reviews of the implementation and how it handled changes to data. The run included failures and repairs; I also authorised additional repair cycles.

What mattered to me was the transfer of understanding. The agent had adapted an existing approach to a new purpose without my teaching it the language step by step. It was working with code that generates other code, something I find demanding because I have to reason about both the generator and what it produces.

To make that work manageable, the approach gives the agent a language specialised for a particular kind of problem: a domain-specific language, or DSL. YIDL is that language. It is also a compiler compiler: it lets us declaratively specify code-generation rules, which produce a generator that then generates application code. Here, the generated code includes Python decorators: functions that build behaviour into application classes. This goes beyond generating a parser that merely recognises the language's syntax.

The language model interprets and composes; the compiler applies deterministic rules. A restricted language can exclude some invalid constructions by design, while validation rejects other mistakes before executable output. YIDL, for example, [rejects references to properties that haven't been defined](https://github.com/owebeeone/yidl/blob/main/tests/generation/test_yidl_lark_parser.py). A valid description can still implement the wrong behaviour. I think combining model proposals with compiler rules improves the chances of getting an implementation right on the first attempt. The resulting project, Undoable, gives me a [measured practical result](https://github.com/owebeeone/yidl-undoable/blob/main/dev-docs/ExperimentResults.md), including review and repair within the run. It doesn't isolate how much improvement came from the DSL.

A second experiment made the lesson sharper.

This task was to generate routine behaviour for data objects, such as comparing their values. The agent decided that its preferred implementation approach required changes to the compiler infrastructure underneath the project. It promoted design preferences into prerequisites and started changing that infrastructure. The work had expanded beyond the task I had given it.

I stopped that detour. A small feasibility check showed that the existing tools could already support the requested outcome. The project was subsequently delivered using that supported route.

My most valuable intervention was recognising that it was solving the wrong problem. Reading more implementation detail would have helped only if it brought me back to that question. Technically competent work can still be wasted work when its purpose has drifted.

Together, those experiences point to a change in the economics of software engineering. We can generate implementation faster than we can absorb it. Making a human read every generated line as a mandatory gate puts the slowest activity directly in the path of every improvement in generation.

We need to become much more deliberate about what humans must understand.

I need to understand the intended behaviour, the architecture, the constraints, and the evidence that the result satisfies them. I need to know which decisions carry consequences beyond the immediate task. I need ways to investigate internals when something fails or a consequential assumption needs scrutiny.

Human readability still has value. But it should no longer override every other consideration at every implementation layer. A generated implementation can be sensible without being organised primarily for someone to read from beginning to end. Its boundaries, behaviour, and failure modes still need to be understandable and inspectable.

Compilers offer a useful analogy. We routinely work above implementation layers whose output we do not inspect instruction by instruction. That works because we have useful abstractions and ways to test and diagnose what crosses their boundaries. The analogy suggests an engineering direction; it doesn't establish that a language model has a compiler's reliability.

We have to build the confidence mechanisms appropriate to these tools.

Passing tests alone cannot tell us that we chose the right problem. An agent can write an implementation and tests that share the same mistaken interpretation. Acceptance examples need to express what we actually want. Some checks need enough independence to challenge the implementation's assumptions. Reviews need to ask where requirements came from, whether the work stayed within scope, and what the evidence leaves unresolved.

This also changes what I want from programming tools. I want important relationships expressed directly, constraints that tools can check, and explanations connected to observable behaviour. I want to see which assumption failed without reconstructing the whole program in my head.

In my own work on [Grip for React](https://github.com/owebeeone/grip-react), that thinking shows up in how parts of an application connect. A part declares what it provides and what it needs; the runtime resolves and maintains those connections. The resulting dependency graph can be inspected. I find that easier to reason about than repeatedly coordinating those relationships through scattered application code.

For generated software, I think that kind of explicit structure becomes especially useful. It gives an agent a defined model to work within and gives a reviewer concrete relationships to examine. The same principle applies well beyond user interfaces: make the rules visible, make violations detectable, and make the consequences traceable.

Software engineering developed around the cost and limitations of humans writing software. As generation changes those costs, our languages, frameworks, review practices, and measures of confidence must change with them.

Human attention should go where it has the greatest effect: choosing the problem, setting the boundaries, challenging assumptions, and demanding evidence. We need engineering systems that let that judgment govern far more code than any individual could read.
