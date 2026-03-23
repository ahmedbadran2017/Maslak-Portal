import { createResource } from "frappe-ui";

export function useDashboard() {
  const adminDashboard = createResource({
    url: "maslak_portal.api.dashboard.get_admin_dashboard",
    cache: "admin_dashboard",
  });

  const clientDashboard = createResource({
    url: "maslak_portal.api.dashboard.get_client_dashboard",
    cache: "client_dashboard",
  });

  return {
    adminDashboard,
    clientDashboard,
  };
}
