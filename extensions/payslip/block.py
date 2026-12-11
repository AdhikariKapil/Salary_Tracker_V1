from extensions.payslip.models import Payslip

BLOCK_TYPE = "payslip_summary"

SPEC = {
    "type": BLOCK_TYPE,
    "title": "Monthly Payslip & 50-30-20 Breakdown",
    "field": {
        "year": {"type": "integer", "required": True},
        "month": {"type": "integer", "required": True},
    },
}


def fill(context: dict, config: dict) -> dict:
    # page-builder hook called when rendering a page containing a payslip_summary
    user_id = context.get("user_id")
    year = context.get("year")
    month = context.get("month")
    if not (user_id and year and month):
        return {"block_type": BLOCK_TYPE, "payslip": None}

    payslip = Payslip.objects.filter(user_id=user_id, year=year, month=month).first()
    if payslip is None:
        return {"block_type": BLOCK_TYPE, "payslip": None}

    return {
        "block_type": BLOCK_TYPE,
        "payslip": {
            "payslip_number": payslip.payslip_number,
            "year": payslip.year,
            "month": payslip.month,
            "total_gross": str(payslip.total_gross),
            "needs_allocation": str(payslip.needs_allocation),
            "wants_allocation": str(payslip.wants_allocation),
            "savings_allocation": str(payslip.savings_allocation),
            "line_items": payslip.line_items,
        },
    }
