# useState, useMemo, useEffect, etc. are footguns in React. Stop using them.

React components don’t need to own state. Keeping that ownership outside rendering code makes it easier to build modular, reusable, independently testable software.

MVC has supplied a foundation for separating application concerns from presentation for more than forty years. The principle is familiar: give application behavior a life outside its presentation. Why are we still putting those responsibilities inside React components?

React’s declarative rendering model is brilliant. Describe the interface, let React update it, and a huge amount of complexity disappears from application code. My objection is to making those same components responsible for owning state, coordinating data, and deciding how application behavior unfolds. In my view, `useState` is a great teaching tool and terrible application infrastructure.

A counter makes it look harmless. A value, a setter, a button. Then the application grows.

Consider a weather display. Someone changes the city while a request is running. The new provider needs coordinates rather than a city name. Two columns need independent locations. Old responses must not overwrite new results. The interface needs to display the outcome, but why should rendering code organize that work?

The hooks give us mechanisms for handling individual pieces:

- [`useState`](https://react.dev/reference/react/useState) stores component state. Copying derived results into another state variable creates another value to synchronize. A setter also doesn’t change the snapshot already captured by a running callback.
- [`useEffect`](https://react.dev/reference/react/useEffect) synchronizes with external systems. Its setup and cleanup follow component commits, dependency changes, and unmounting. Missing dependencies can leave stale closures; unnecessarily changing object or function dependencies can restart work. React’s [dependency lint](https://react.dev/reference/eslint-plugin-react-hooks/lints/exhaustive-deps) addresses these problems explicitly.
- [`useMemo`](https://react.dev/reference/react/useMemo) caches calculations, and [`useCallback`](https://react.dev/reference/react/useCallback) caches function identities. They can reduce repeated work or identity churn, but they also make dependencies and cache lifetime part of the component’s coordination burden. A memoized value is not a durable model owner.
- [`useRef`](https://react.dev/reference/react/useRef) retains a mutable value without making changes trigger rendering. That is useful for DOM integration. Used to keep application data “current” alongside state and effects, it introduces another storage location whose consistency the author must manage.

My objection is architectural: application behavior should have an owner whose semantics make sense independently of rendering.

Moving logic into a custom hook may shorten a component. It doesn’t, by itself, establish ownership independent of React. Requests still need cancellation or stale-result handling. Computations still have dependencies. Resources still need cleanup. The complexity exists; where it lives determines what must understand it, how we test it, and where we can reuse it.

My boundary is straightforward. Components render values and report intent. Models own state and transitions. A data-flow system connects producers to consumers and coordinates their declared dependencies.

I built **[Grip React](https://github.com/owebeeone/grip-react)** around that boundary. A *grip* is a typed identifier for a value or capability. A *tap* produces values and declares what it needs. A context supplies the surroundings in which those requirements are resolved. React reads the resulting values through `useGrip`.

Here is an abbreviated adaptation of the [weather column](https://github.com/owebeeone/grip-react-demo/blob/main/src/readme/WeatherColumn.tsx), with imports and surrounding layout omitted:

```tsx
function WeatherColumn() {
  const location = useSelectGrip(LOCATION, LOCATION_TAP);
  const temperature = useGrip(TEMPERATURE);

  return (
    <>
      <label>
        Location
        <select {...location}>
          <option>Sydney</option>
          <option>Paris</option>
        </select>
      </label>
      <output>{temperature == null ? 'Loading' : `${temperature} °C`}</output>
    </>
  );
}
```

`useSelectGrip` binds the control to a location value and its supplied mutator. The component knows the contracts it consumes. It imports no weather service, geocoder, or concrete state owner.

The [composition code](https://github.com/owebeeone/grip-react-demo/blob/main/src/readme/WeatherColumns.tsx) creates two scopes and seeds a location atom in each: Sydney and Paris. Both render the same column. Changing one location leaves the other alone. State is specific to an instance without being stored inside that rendering component or put into one undifferentiated global store.

The [producers](https://github.com/owebeeone/grip-react-demo/blob/main/src/readme/providers.ts) declare these contracts:

| Producer | Requires from the consuming context | Provides |
| --- | --- | --- |
| Mock weather | `LOCATION` | `TEMPERATURE` |
| Coordinate weather | `COORDINATES` | `TEMPERATURE` |
| Geocoder | `LOCATION` | `COORDINATES` |

The coordinate producer receives an abort signal and derives its request key from the coordinates. Request handling belongs there. The introduction uses deterministic fixtures so the composition is reproducible without a network service.

The [runtime setup](https://github.com/owebeeone/grip-react-demo/blob/main/src/readme/runtime.ts) registers the geocoder and uses matcher bindings to select the weather provider. These are the actual binding declarations from that composition function:

```ts
grok.addBinding({
  id: 'mock-weather',
  query: withOneOf(SOURCE, 'mock', 10).build(),
  tap: createMockWeatherTap(),
  baseScore: 5,
});
grok.addBinding({
  id: 'coordinate-weather',
  query: withOneOf(SOURCE, 'coordinates', 10).build(),
  tap: createCoordinateWeatherTap(),
  baseScore: 5,
});
```

When `SOURCE` selects coordinate weather, the runtime resolves its coordinates requirement through the geocoder, using the requesting column’s location:

```text
LOCATION → Geocoder → COORDINATES → Weather producer → TEMPERATURE
```

Neither the column nor the weather producer calls the geocoder. Each producer declares its own requirements; the runtime resolves and maintains the connections. The column continues reading the same grips when the selected supplier requires a different dependency chain.

There is a useful analogy to dynamic linking: a consumer declares required symbols, suppliers provide implementations, and a linker resolves them. Grip applies that principle to typed, reactive requirements resolved in context. The analogy explains supplier independence; the reactive graph also has changing values, subscriptions, and producer lifetimes to manage.

This removes specific work from the view: assembling the dependency sequence, passing parameters between services, coordinating their updates, and rebuilding those connections when the supplier changes. The application still implements the producers, business rules, service adapters, error policy, and composition rules. Those are meaningful responsibilities with explicit boundaries.

Subscriptions still connect Grip to React. The integration manages them and uses React hooks internally. Application consumers avoid implementing that coordination repeatedly. The framework-independent core owns data resolution; the renderer integration observes its results.

That boundary is visible in the [executable tests](https://github.com/owebeeone/grip-react-demo/blob/main/tests/readmeWeather.test.tsx). One test supplies coordinates and an injected service, then queries the weather producer without mounting React. Another renders the column with supplied values, without any weather or geocoding producer. The composition test switches suppliers while retaining the existing column control. Testing each side independently follows from the contracts.

The same explicit relationships make inspection useful. In the [live demo](https://owebeeone.github.io/grip-react-demo/), open **Weather**, then **Show Graph**. Grey links show context relationships; green links show resolved data connections. The graph exposes which suppliers currently feed which consumers. Debugging and instrumentation can operate on those relationships rather than reconstructing them from scattered component effects.

Declared state also gives persistence a place to attach. Grip’s [atom implementation](https://github.com/owebeeone/grip-core/blob/main/src/core/atom_tap.ts) exposes optional capture, apply, and subscription hooks for share-declared state. A configured adapter can encode supported values and apply restored values through that boundary. The application must still define durable identities, scope, encoding, and restoration policy. DOM nodes, sockets, and arbitrary function handles are not automatically recoverable state. Keeping a context alive in memory is not persistence.

There is a learning boundary: contracts, scopes, producer declarations, and resolution rules. Count what they replace as well as what they introduce. Connection wiring, synchronization, and lifecycle coordination otherwise become code that each feature must implement, test, and maintain. In this example, one consumer survives independent instances, a supplier change, and an additional dependency without being rewritten.

I also see this as a useful direction for LLM-assisted development. Explicit requirements and providers give an agent a concrete structure to follow and less connection code to improvise. For me, that is a concrete reason to prefer declarative contracts when working with coding agents. The demo’s [architecture guard](https://github.com/owebeeone/grip-react-demo/blob/main/scripts/no-react-state.test.mjs) makes the chosen hook restriction executable for human and generated code alike.

DOM measurement, focus, and layout still involve the actual interface. Nor does external ownership automatically make rendering faster: notification and subscription granularity matter, and performance claims need measurement. The architectural gain is that application coordination has an independent home, while React does what it does exceptionally well.

React’s strength is declarative rendering. Let components render state and report intent. Give state ownership and application behavior their own architecture. Stop making the view responsible for both.

---

**Author note — verification needed before adding the Gryth persistence example:** The inspected project calls the substrate **Glade**, not Glide. The local Glade code contains a Grip Share binder that captures declared tap values and applies folded operations, plus a node store that persists operation logs. However, the inspected Gryth UI bootstrap registers its current taps without that integration; its integration proposal explicitly lists attaching Glade as unfinished. A read-only check of the published bootstrap showed the same composition. I could not verify the specific claim that Gryth restores its desktop after a browser reload, so this draft does not assert it. To include that example, identify the checkout or implementation that wires restoration into Gryth and the test or reproducible run showing exactly which state returns. Graph inspection and live-context reuse do not establish that guarantee.
