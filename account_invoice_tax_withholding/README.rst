.. |company| replace:: ADHOC SA

.. |company_logo| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-logo.png
   :alt: ADHOC SA
   :target: https://www.adhoc.com.ar

.. |icon| image:: https://raw.githubusercontent.com/ingadhoc/maintainer-tools/master/resources/adhoc-icon.png

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.png
   :target: https://www.gnu.org/licenses/agpl
   :alt: License: AGPL-3

===============================
Account Invoice Tax Withholding
===============================

This module shows the withholding taxes of a vendor bill in the "Add/update" tax wizard of ``account_invoice_tax``, with the amount computed by Odoo and read-only. It is installed automatically when ``account_invoice_tax`` and ``l10n_account_withholding_tax`` are both installed.

Key Features
============

* **Withholding taxes listed in the wizard**: withholding taxes have no tax line on the bill, so the base wizard does not list them. This module adds one line per withholding tax set on the product lines, also when the wizard is opened again.
* **Computed amount**: the amount of each withholding tax is the one Odoo computes for it on the bill, the same computation as the "Withhold Due" total, split by tax. Amounts on vendor refunds are shown with the sign of a vendor bill.
* **Read-only amount**: the amount of a withholding tax cannot be edited in the wizard. On a line just added, it shows the amount computed as if the tax were linked to every product line.
* **Add and remove withholding taxes**: a withholding tax added in the wizard is linked to every product line, and a withholding tax removed from the wizard is unlinked from every product line.
* **No manual amount**: no manual amount is stored or applied for withholding taxes. Other taxes keep the behavior of ``account_invoice_tax``.
* **Taxes set directly on the lines**: only withholding taxes set directly on the product lines are listed, not the ones inside a group of taxes.

Installation
============

This module is installed automatically when ``account_invoice_tax`` and ``l10n_account_withholding_tax`` are installed.

Configuration
=============

No additional configuration is required.

Usage
=====

1. Open a vendor bill or vendor refund in draft state.
2. Click "Add/update" next to the tax totals.
3. The wizard lists the withholding taxes of the bill with their computed amount, read-only.
4. Add a withholding tax to link it to every product line, or remove it to unlink it from every product line.
5. Click "Update" to apply the changes.

.. image:: https://odoo-community.org/website/image/ir.attachment/5784_f2813bd/datas
   :alt: Try me on Runbot
   :target: http://runbot.adhoc.com.ar/

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/ingadhoc/account-invoicing/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smashing it by providing a detailed and welcomed feedback.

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
