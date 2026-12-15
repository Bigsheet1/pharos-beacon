export const usePathname = () => window.__PATHNAME__ || "/";
export const useRouter = () => ({ push() {}, replace() {}, back() {}, refresh() {}, prefetch() {} });
export const useSearchParams = () => new URLSearchParams("");
export const useParams = () => ({});
export const redirect = () => {}; export const notFound = () => {};
