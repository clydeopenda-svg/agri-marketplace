// Prices and quantities as shoppers read them: "KES 3,200", "2.5 kg".
const number = new Intl.NumberFormat("en-KE", { maximumFractionDigits: 2 });

export const formatKes = (amount) => `KES ${number.format(amount)}`;

const UNCOUNTED = new Set(["kg", "g", "ml"]);

export function formatQuantity(quantity, unit) {
  let label = unit;
  if (quantity !== 1 && !UNCOUNTED.has(unit.toLowerCase()) && !unit.endsWith("s")) {
    label = /(ch|sh|x)$/.test(unit) ? `${unit}es` : `${unit}s`;
  }
  return `${number.format(quantity)} ${label}`;
}
