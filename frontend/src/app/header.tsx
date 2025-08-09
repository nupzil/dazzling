import { MenuIcon, XIcon } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Button } from "@/components/ui/button.tsx";
import { Drawer, DrawerClose, DrawerContent, DrawerTitle, DrawerTrigger } from "@/components/ui/drawer.tsx";
import { cn } from "@/lib/utils.ts";

// Define your navigation items
const navItems = [
  { name: "Images", href: "/images" },
  { name: "Videos", href: "/videos" },
  { name: "Groups", href: "/groups" },
  { name: "Tags", href: "/tags" },
  { name: "Similar", href: "/similar" },
  { name: "Statistics", href: "/statistics" },
  { name: "Favorites", href: "/favorites" },
  { name: "Trash", href: "/trash" },
  { name: "Settings", href: "/settings" },
];

export function useHideOnScroll({ offset = 56, threshold = 8 }: { offset?: number; threshold?: number } = {}) {
  const lastYRef = useRef(0);
  const [hidden, setHidden] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      const currentY = window.scrollY;
      if (Math.abs(currentY - lastYRef.current) < threshold) return;
      if (currentY > offset && currentY > lastYRef.current) {
        setHidden(true);
      } else if (currentY < lastYRef.current) {
        setHidden(false);
      }
      lastYRef.current = currentY;
    };

    const onScroll = () => requestAnimationFrame(handleScroll);
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, [offset, threshold]);

  return hidden;
}

export default function Header() {
  const pathname = useLocation().pathname;
  const [isSticky, setIsSticky] = useState(true);
  const isHidden = useHideOnScroll({ offset: 68, threshold: 10 });

  const isActive = (href: string): boolean => {
    // 子路径高亮的话总数感觉奇怪
    // if (pathname === href) return true;
    // return href !== "/" && pathname.startsWith(href);
    return pathname === href;
  };

  useEffect(() => {
    const handleScroll = () => {
      const stickyThreshold = 24;
      const currentScrollY = window.scrollY;
      if (currentScrollY > stickyThreshold) {
        setIsSticky(true);
      } else {
        setIsSticky(false);
      }
    };
    handleScroll();
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <header
      className={`
        fixed top-0 left-0 w-full z-50 transition-all duration-300 
        ${isSticky ? "bg-white/80 backdrop-blur-sm shadow-md" : "bg-transparent"}
        ${isHidden ? "-translate-y-full" : "translate-y-0"}
      `}
    >
      <div className="mx-auto max-w-7xl py-1 md:py-2.5 px-2 md:px-6 flex justify-between items-center">
        <Link
          to="/"
          className={cn(
            "text-2xl md:text-3xl font-extrabold tracking-tight relative bg-clip-text text-primary",
            "transition-all duration-300 ease-in-out",
            isSticky
              ? "bg-gradient-to-r from-blue-500 to-purple-600"
              : "from-gray-900 to-gray-800 dark:from-white dark:to-gray-200",
          )}
          style={{
            filter: isSticky ? "drop-shadow(2px 2px 4px rgba(0,0,0,0.2))" : "none",
            backgroundImage: isSticky
              ? "linear-gradient(to right, var(--tw-gradient-stops))"
              : "linear-gradient(to right, var(--tw-gradient-stops))",
          }}
        >
          Dazzling
        </Link>

        <nav className="max-md:hidden">
          <ul className="flex space-x-6">
            {navItems.map((item) => (
              <li key={item.name}>
                <Link
                  to={item.href}
                  className={cn(
                    "text-lg font-medium transition-colors duration-200",
                    isActive(item.href)
                      ? "text-primary border-b-2 border-primary"
                      : "text-gray-700 hover:text-primary ",
                  )}
                >
                  {item.name}
                </Link>
              </li>
            ))}
          </ul>
        </nav>

        <Drawer direction="left">
          <DrawerTrigger asChild>
            <Button variant="ghost" size="icon" className="md:hidden">
              <MenuIcon className="h-8 w-8" />
            </Button>
          </DrawerTrigger>
          <DrawerContent
            aria-describedby={undefined}
            className="max-w-[50%] left-0 top-0 h-full w-full rounded-none border-r bg-white px-2 py-2 shadow-lg"
          >
            <div className="flex items-center justify-between mb-6">
              <DrawerTitle className="text-lg font-extrabold tracking-tight relative bg-clip-text text-primary">
                Dazzling
              </DrawerTitle>
              <DrawerClose asChild>
                <Button variant="ghost" size="icon">
                  <XIcon className="h-5 w-5" />
                </Button>
              </DrawerClose>
            </div>

            <nav className="flex flex-col space-y-4">
              {navItems.map((item) => (
                <DrawerClose asChild key={item.name}>
                  <Link
                    to={item.href}
                    className={cn(
                      "text-base font-medium px-2 py-2 rounded-md transition-colors duration-200",
                      isActive(item.href)
                        ? "bg-primary text-white"
                        : "text-gray-700 hover:bg-gray-100 hover:text-primary",
                    )}
                  >
                    {item.name}
                  </Link>
                </DrawerClose>
              ))}
            </nav>
          </DrawerContent>
        </Drawer>
      </div>
    </header>
  );
}
