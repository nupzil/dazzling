import "nprogress/nprogress.css";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "@/globals.css";
import RootLayout from "@/app/layout.tsx";
import Routes from "@/app/router.tsx";

createRoot(document.getElementById("root")!).render(
  <BrowserRouter basename="/web">
    <RootLayout>
      <Routes />
    </RootLayout>
  </BrowserRouter>,
);
