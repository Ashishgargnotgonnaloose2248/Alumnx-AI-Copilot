import { Dashboard } from "@/components/admin/Dashboard";
import { Header } from "@/components/layout/Header";

export default function AdminPage() {
  return (
    <>
      <div className="grid-bg" />
      <Header />
      <Dashboard />
    </>
  );
}
