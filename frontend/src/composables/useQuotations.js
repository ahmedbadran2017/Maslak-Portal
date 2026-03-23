import { createResource } from "frappe-ui";

export function useQuotations() {
  const quotations = createResource({
    url: "maslak_portal.api.quotations.get_quotations",
    cache: "maslak_quotations",
  });

  const quotationDetail = createResource({
    url: "maslak_portal.api.quotations.get_quotation",
  });

  const createQuotation = createResource({
    url: "maslak_portal.api.quotations.create_quotation",
  });

  const updateStatus = createResource({
    url: "maslak_portal.api.quotations.update_quotation_status",
  });

  return {
    quotations,
    quotationDetail,
    createQuotation,
    updateStatus,
  };
}
