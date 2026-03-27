frappe.listview_settings['CRM Razorpay Transaction'] = {
    onload: function(listview) {
        listview.page.add_inner_button(__('Fetch Recent Payments'), function() {
            frappe.call({
                method: "crm.api.razorpay_api.sync_recent_payments",
                args: {
                    hours: 24 // Fetch up to 24 hours back when manually triggered
                },
                freeze: true,
                freeze_message: __('Syncing Razorpay payments...'),
                callback: function(r) {
                    if (!r.exc) {
                        frappe.msgprint({
                            message: __('Successfully synced latest payments from Razorpay.'),
                            title: __('Sync Complete'),
                            indicator: 'green'
                        });
                        listview.refresh();
                    }
                }
            });
        });
    }
};
