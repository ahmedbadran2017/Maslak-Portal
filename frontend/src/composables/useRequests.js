import { createResource } from "frappe-ui";

export function useRequests() {
  const requests = createResource({
    url: "maslak_portal.api.requests.get_requests",
    cache: "sourcing_requests",
  });

  const requestDetail = createResource({
    url: "maslak_portal.api.requests.get_request",
  });

  const createRequest = createResource({
    url: "maslak_portal.api.requests.create_request",
  });

  const updateStatus = createResource({
    url: "maslak_portal.api.requests.update_request_status",
  });

  return {
    requests,
    requestDetail,
    createRequest,
    updateStatus,
  };
}
