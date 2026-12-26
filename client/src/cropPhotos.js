// Photo to use when a farmer hasn't added one, matched on the crop's name.
const PHOTOS = [
  [/tomato|nyanya/i, "1561136594-7f68413baa99"],
  [/onion|kitunguu/i, "1618512496248-a07fe83aa8cb"],
  [/spinach|sukuma|kale|greens/i, "1576045057995-568f588f82fb"],
  [/carrot/i, "1447175008436-054170c2e979"],
  [/potato|viazi/i, "1518977676601-b53f82aba655"],
  [/mango|embe/i, "1601493700631-2b16ec4b4716"],
  [/maize|corn|mahindi/i, "1551754655-cd27e38d2076"],
  [/egg|mayai/i, "1518569656558-1f25e69d93d7"],
  [/banana|ndizi/i, "1571771894821-ce9b6c11b08e"],
  [/avocado/i, "1523049673857-eb18f1d7b578"],
  [/watermelon|tikiti/i, "1587049352846-4a222e784d38"],
  [/pineapple|nanasi/i, "1550258987-190a2d41a8ba"],
];

const MARKET_STALL = "1506484381205-f7945653044d";

const photoUrl = (id) => `https://images.unsplash.com/photo-${id}?w=600&q=70`;

export const fallbackPhoto = photoUrl(MARKET_STALL);

export function cropPhoto(name) {
  const match = PHOTOS.find(([pattern]) => pattern.test(name));
  return match ? photoUrl(match[1]) : fallbackPhoto;
}
