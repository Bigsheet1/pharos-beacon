export default function Image({ src, alt, width, height, priority, ...rest }) { return <img src={typeof src === "string" ? src : src?.src} alt={alt} width={width} height={height} {...rest} />; }
