import { createResource } from "frappe-ui";

export function useInvoices() {
  const invoices = createResource({
    url: "maslak_portal.api.invoices.get_invoices",
    cache: "maslak_invoices",
  });

  const invoiceDetail = createResource({
    url: "maslak_portal.api.invoices.get_invoice",
  });

  const createInvoice = createResource({
    url: "maslak_portal.api.invoices.create_invoice",
  });

  const recordPayment = createResource({
    url: "maslak_portal.api.invoices.record_payment",
  });

  return {
    invoices,
    invoiceDetail,
    createInvoice,
    recordPayment,
  };
}
