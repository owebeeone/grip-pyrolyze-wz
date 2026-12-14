# useState, useMemo, useEffect, etc. are footguns in React. Stop using them.

React components don’t need to own state. Keeping that ownership outside rendering code makes it easier to build modular, reusable, independently testable software.

MVC has been an established pattern for separating application concerns from presentation for more than forty years. Why are we still putting those responsibilities inside React components?

React’s declarative rendering model is brilliant. Describe the interface, let React update it, and a huge amount of complexity disappears from application code. That is a valuable abstraction.

My objection is to making those same components responsible for owning state, coordinating data, and deciding how application behavior unfolds. In my view, `useState` is a great teaching tool and terrible application infrastructure.

A counter makes it look harmless. A value, a setter, a button. Then the application grows.

Consider a search interface. Someone enters a query. A request starts. Another query arrives before the first request finishes. Results need filtering and sorting. Loading and error states need updating. An old response must not overwrite a newer one.

The interface needs to display those outcomes and report user input. But why should rendering code own the rules governing requests, stale responses, and derived results?

Those rules describe the behavior of a search system. They should remain meaningful—and testable—without rendering a search box.

React provides different tools for different pieces of this work: [`useState`](https://react.dev/reference/react/useState) stores component state, [`useMemo`](https://react.dev/reference/react/useMemo) caches a calculation, and [`useEffect`](https://react.dev/reference/react/useEffect) synchronizes with external systems. Their different API categories don’t answer the architectural question: **where should those responsibilities live?**

My boundary is straightforward. Components render values and report intent. Models and the surrounding data-flow system own state, decide transitions, and coordinate work.

The complexity still exists. Requests still need cancellation or stale-result handling. Computations still have dependencies. Resources still need cleanup. Moving that responsibility changes what must understand it, how it can be tested, and where it can be reused.

That separation has practical consequences:

- Application behavior can be exercised without mounting a component.
- A view can be tested with supplied values and actions, without reproducing the machinery that produces them.
- Multiple views can use the same behavior without copying it into their own rendering lifecycles.
- Changing the interface need not mean rewriting the system that supplies its data.

Moving logic into a custom hook may make a component shorter. It doesn’t, by itself, give that logic a lifecycle independent of React.

Nor does external ownership mean putting everything into one global store. State can belong to one editor, one workspace, or one instance of a view while being managed outside the rendering component. Scope and ownership are separate decisions.

There is still work that belongs in the view. Measuring a rendered element or coordinating focus involves the actual interface. My objection is to making the rendering lifecycle the organizing principle for application data and behavior.

External ownership also doesn’t automatically guarantee better performance. The update mechanism matters. A useful design must connect changes to the views that consume them, without making every consumer respond to unrelated updates.

I’ve built and used an alternative, and that experience has convinced me that component-owned state is a choice we should question much more seriously. I can share that implementation separately. The architectural question stands on its own.

React’s strength is declarative rendering. Let components render state and report intent. Give state ownership and application behavior their own architecture. Stop making the view responsible for both.
