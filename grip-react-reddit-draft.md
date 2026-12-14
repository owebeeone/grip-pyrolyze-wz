# `useState`, `useMemo`, `useEffect`, etc. are footguns. Stop using them.

React components don’t need to own state, and React’s state hooks make them take on that responsibility at the expense of modularity, reusability, and independent testability.

MVC has been an established pattern for separating application state and behavior from presentation for more than forty years. Why are we still putting those responsibilities inside React components?

With **[Grip React](https://github.com/owebeeone/grip-react)**, components render state and report user intent. Models own the state and decide what changes.

That means independently testable behavior, reusable models, and localized updates.

Here’s an abbreviated version of the coin demo’s view (imports, other fields, and styling omitted):

```tsx
function CoinColumn() {
  const source = useGrip(COIN_SOURCE);
  const sourceTap = useGrip(COIN_SOURCE_TAP);
  const price = useGrip(COIN_PRICE_USD);

  return (
    <>
      <select value={source ?? 'mock'} onChange={(event) => {
        sourceTap?.set(event.target.value as CoinSource);
      }}>
        <option value="mock">MockCoin</option>
        <option value="coinbase">Coinbase</option>
        <option value="binance">Binance</option>
      </select>
      <output>{price ?? '—'}</output>
    </>
  );
}
```

The view subscribes to values and forwards the selection. Outside the component, Grip’s matcher selects the data provider for that source. The view keeps reading the same grips.

[Full component](https://github.com/owebeeone/grip-react-demo/blob/main/src/CoinColumn.tsx) · [State and matcher setup](https://github.com/owebeeone/grip-react-demo/blob/main/src/coinScope.ts)

What responsibility actually requires those hooks inside the view?
