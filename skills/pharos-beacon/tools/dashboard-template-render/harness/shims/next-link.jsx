import { forwardRef } from "react";
const Link = forwardRef(function Link({ href, prefetch, replace, scroll, shallow, passHref, legacyBehavior, ...rest }, ref) {
  const h = typeof href === "string" ? href : (href?.pathname ?? "#");
  return <a ref={ref} href={h} {...rest} />;
});
export default Link;
