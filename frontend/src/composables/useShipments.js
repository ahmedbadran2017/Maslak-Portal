import { createResource } from "frappe-ui";

export function useShipments() {
  const shipments = createResource({
    url: "maslak_portal.api.shipments.get_shipments",
    cache: "maslak_shipments",
  });

  const shipmentDetail = createResource({
    url: "maslak_portal.api.shipments.get_shipment",
  });

  const createShipment = createResource({
    url: "maslak_portal.api.shipments.create_shipment",
  });

  const updateStatus = createResource({
    url: "maslak_portal.api.shipments.update_shipment_status",
  });

  const updateTracking = createResource({
    url: "maslak_portal.api.shipments.update_shipment_tracking",
  });

  return {
    shipments,
    shipmentDetail,
    createShipment,
    updateStatus,
    updateTracking,
  };
}
