import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { Outlet, useLocation } from "react-router-dom";
import { AppHeader } from "@/components/layout/AppHeader";
import { MobileNavDrawer } from "@/components/layout/MobileNavDrawer";
import { SidebarNav } from "@/components/layout/SidebarNav";
import { WORKFLOW_ROUTES } from "@/config/navigation";
import { PAGE_TRANSITION } from "@/lib/motion";

export function AppShell() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const location = useLocation();

  const currentRoute =
    WORKFLOW_ROUTES.find((route) => route.path === location.pathname) ??
    WORKFLOW_ROUTES[0];

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:z-30 lg:flex lg:w-[272px] lg:flex-col lg:border-r lg:border-sidebar-border">
        <SidebarNav layoutIdPrefix="desktop" />
      </aside>

      {/* Mobile / Tablet Slide-over Drawer */}
      <MobileNavDrawer
        open={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
      />

      {/* Main Column */}
      <div className="app-canvas-atmosphere flex min-w-0 flex-1 flex-col lg:pl-[272px]">
        <AppHeader
          currentRoute={currentRoute}
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
        />

        <main className="flex-1 px-4 py-6 sm:px-6 lg:px-10 lg:py-8">
          <div className="mx-auto w-full max-w-[1080px]">
            <AnimatePresence mode="wait">
              <motion.div
                key={location.pathname}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={PAGE_TRANSITION}
              >
                <Outlet />
              </motion.div>
            </AnimatePresence>
          </div>
        </main>
      </div>
    </div>
  );
}
