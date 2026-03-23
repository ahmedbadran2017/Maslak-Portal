import { createResource } from "frappe-ui";

export function useClients() {
  const clients = createResource({
    url: "maslak_portal.api.clients.get_clients",
    cache: "maslak_clients",
  });

  const clientDetail = createResource({
    url: "maslak_portal.api.clients.get_client",
  });

  const updateClient = createResource({
    url: "maslak_portal.api.clients.update_client",
  });

  const setupPortalAccess = createResource({
    url: "maslak_portal.api.clients.setup_client_portal_access",
  });

  return {
    clients,
    clientDetail,
    updateClient,
    setupPortalAccess,
  };
}
