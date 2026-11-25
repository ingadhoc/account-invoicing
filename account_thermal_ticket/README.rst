.. |company| replace:: ADHOC SA

.. |company_logo| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-logo.png
   :alt: ADHOC SA
   :target: https://www.adhoc.com.ar

.. |icon| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-icon.png

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.png
   :target: https://www.gnu.org/licenses/agpl
   :alt: License: AGPL-3

========================================
Thermal Invoice Ticket for 80mm Printers
========================================

Adds an invoice ticket for 80mm thermal paper, built only with data of the ``account`` module, so it works with any localization.

Installation
============

To install this module, you need to:

#. Install the module from the Apps menu. It only depends on ``account``.

Configuration
=============

To configure this module, you need to:

#. Go to the company form and set **Show company data on thermal ticket**. When it is unchecked, the ticket omits the issuer header (logo, name, address) and the contact details of the footer.

Usage
=====

Open an invoice and use the **Print Thermal Ticket** button of the form. The ticket opens in its own window with the print dialog.

The ticket includes:

* Issuer: logo, name, branch and address. The logo is taken from the issuer, then the company, then the root company of the group; Odoo's default placeholder logo is skipped.
* Number, date, time and due date of the invoice, and the customer data.
* One block per line: description and amount, then quantity, unit price and discount.
* Subtotal, taxes by group and total. When the prices include taxes, the ticket goes straight to the total.
* Reference to the reversed document on credit notes.

The report is not offered in the Print menu: the button is the only way in, so localization modules can pick their own template through ``_get_thermal_receipt_report_name()``.

Credits
=======

Images
------

* |company| |icon|

Contributors
------------

Maintainer
----------

|company_logo|

This module is maintained by the |company|.

To contribute to this module, please visit https://www.adhoc.com.ar.
