import { MotionConfig } from "motion/react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "@/components/layout/AppShell";
import { BudgetPlanPage } from "@/pages/BudgetPlanPage";
import { CampaignPage } from "@/pages/CampaignPage";
import { PerformancePage } from "@/pages/PerformancePage";
import { RecommendationsPage } from "@/pages/RecommendationsPage";
import { StagedInvestmentPage } from "@/pages/StagedInvestmentPage";

export function App() {
  return (
    <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <Routes>
          <Route element={<AppShell />}>
            <Route path="/" element={<CampaignPage />} />
            <Route path="/recommendations" element={<RecommendationsPage />} />
            <Route path="/budget" element={<BudgetPlanPage />} />
            <Route path="/stages" element={<StagedInvestmentPage />} />
            <Route path="/performance" element={<PerformancePage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </MotionConfig>
  );
}

export default App;
