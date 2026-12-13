import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_invoice_pdf(invoice, output_dir: str, company_info: dict) -> str:
    """
    Generate a professional PDF invoice using ReportLab and return the saved file path.
    """
    os.makedirs(output_dir, exist_ok=True)
    safe_num = invoice.invoice_number.replace("/", "-").replace("\\", "-")
    file_path = os.path.join(output_dir, f"{safe_num}.pdf")

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CompanyTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4,
    )
    muted_style = ParagraphStyle(
        "Muted",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#475569"),
        leading=13,
    )
    normal_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#0f172a"),
        leading=14,
    )

    entry = invoice.transport_entry
    party = entry.party if entry else None
    vehicle = entry.vehicle if entry else None

    elements = []

    # Header Table: Company Info vs Invoice Metadata
    company_block = [
        Paragraph(company_info.get("name", "FleetFlow Logistics Pvt. Ltd."), title_style),
        Paragraph(company_info.get("address", ""), muted_style),
        Paragraph(
            f"Phone: {company_info.get('phone', '')} | Email: {company_info.get('email', '')}",
            muted_style,
        ),
    ]
    invoice_meta_block = [
        Paragraph("<b>TAX / TRANSPORT INVOICE</b>", normal_style),
        Paragraph(f"<b>Invoice No:</b> {invoice.invoice_number}", normal_style),
        Paragraph(
            f"<b>Invoice Date:</b> {invoice.invoice_date.isoformat() if invoice.invoice_date else ''}",
            normal_style,
        ),
    ]
    header_table = Table(
        [[company_block, invoice_meta_block]],
        colWidths=[105 * mm, 69 * mm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 1.5, colors.HexColor("#0f172a")),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    elements.append(header_table)
    elements.append(Spacer(1, 12))

    # Billed To & Dispatch Details
    party_lines = [
        Paragraph("<b>BILLED TO</b>", muted_style),
        Paragraph(f"<b>{party.party_name if party else 'N/A'}</b>", normal_style),
        Paragraph(party.address if party and party.address else "Address not provided", muted_style),
        Paragraph(
            f"<b>GSTIN:</b> {party.gstin if party and party.gstin else 'Not Provided'}",
            normal_style,
        ),
    ]
    dispatch_lines = [
        Paragraph("<b>DISPATCH DETAILS</b>", muted_style),
        Paragraph(
            f"<b>DC Number:</b> {entry.dc_number if entry and entry.dc_number else 'N/A'}",
            normal_style,
        ),
        Paragraph(
            f"<b>Transport Date:</b> {entry.transport_date.isoformat() if entry and entry.transport_date else ''}",
            normal_style,
        ),
        Paragraph(
            f"<b>Vehicle:</b> {vehicle.vehicle_number if vehicle else 'N/A'} ({vehicle.vehicle_type if vehicle and vehicle.vehicle_type else 'Standard'})",
            normal_style,
        ),
    ]
    meta_table = Table([[party_lines, dispatch_lines]], colWidths=[87 * mm, 87 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(meta_table)
    elements.append(Spacer(1, 16))

    # Line Item Table
    qty = float(entry.quantity) if entry and entry.quantity is not None else 0.0
    rate = float(entry.rate) if entry and entry.rate is not None else 0.0
    total = float(invoice.total_amount) if invoice.total_amount is not None else 0.0
    route_desc = f"{entry.loading} to {entry.unloading}" if entry else "Transportation Service"

    items_data = [
        ["Description / Route", "DC No.", "Quantity", "Rate (INR)", "Amount (INR)"],
        [
            route_desc,
            entry.dc_number if entry and entry.dc_number else "-",
            f"{qty:,.2f}",
            f"Rs. {rate:,.2f}",
            f"Rs. {total:,.2f}",
        ],
        ["", "", "", "Total Amount", f"Rs. {total:,.2f}"],
    ]
    items_table = Table(
        items_data,
        colWidths=[64 * mm, 26 * mm, 24 * mm, 28 * mm, 32 * mm],
    )
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOX", (0, 0), (-1, 1), 0.5, colors.HexColor("#cbd5e1")),
                ("INNERGRID", (0, 0), (-1, 1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("FONTNAME", (3, 2), (4, 2), "Helvetica-Bold"),
                ("BACKGROUND", (3, 2), (4, 2), colors.HexColor("#eff6ff")),
                ("BOX", (3, 2), (4, 2), 0.5, colors.HexColor("#93c5fd")),
            ]
        )
    )
    elements.append(items_table)
    elements.append(Spacer(1, 24))

    elements.append(
        Paragraph(
            "This is a computer-generated invoice from FleetFlow Transport Management System.",
            muted_style,
        )
    )

    doc.build(elements)
    return file_path


def export_transport_excel(entries: list, output_dir: str) -> str:
    """
    Export filtered transportation records to a formatted Excel (.xlsx) workbook using OpenPyXL.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(output_dir, f"fleetflow_report_{timestamp}.xlsx")

    wb = Workbook()
    ws = wb.active
    ws.title = "Transport Records"

    headers = [
        "Entry ID",
        "Transport Date",
        "Party Name",
        "DC Number",
        "Vehicle Number",
        "Vehicle Type",
        "Loading Location",
        "Unloading Location",
        "Quantity",
        "Rate (INR)",
        "Amount (INR)",
        "Invoice Number",
    ]
    ws.append(headers)

    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    for entry in entries:
        data = entry.to_dict() if hasattr(entry, "to_dict") else entry
        ws.append(
            [
                data.get("entry_id"),
                data.get("transport_date") or "",
                data.get("party_name") or "",
                data.get("dc_number") or "",
                data.get("vehicle_number") or "",
                data.get("vehicle_type") or "",
                data.get("loading") or "",
                data.get("unloading") or "",
                float(data.get("quantity") or 0),
                float(data.get("rate") or 0),
                float(data.get("amount") or 0),
                data.get("invoice_number") or "Pending",
            ]
        )

    last_data_row = ws.max_row
    for row_idx in range(2, last_data_row + 1):
        ws.cell(row=row_idx, column=9).number_format = "#,##0.00"
        ws.cell(row=row_idx, column=10).number_format = "₹#,##0.00"
        ws.cell(row=row_idx, column=11).number_format = "₹#,##0.00"
        for col_idx in range(1, len(headers) + 1):
            ws.cell(row=row_idx, column=col_idx).border = thin_border

    # Summary row
    total_row = last_data_row + 1
    ws.cell(row=total_row, column=8, value="TOTAL").font = Font(bold=True)
    if last_data_row >= 2:
        ws.cell(row=total_row, column=9, value=f"=SUM(I2:I{last_data_row})")
        ws.cell(row=total_row, column=11, value=f"=SUM(K2:K{last_data_row})")
    else:
        ws.cell(row=total_row, column=9, value=0)
        ws.cell(row=total_row, column=11, value=0)

    ws.cell(row=total_row, column=9).font = Font(bold=True)
    ws.cell(row=total_row, column=9).number_format = "#,##0.00"
    ws.cell(row=total_row, column=11).font = Font(bold=True)
    ws.cell(row=total_row, column=11).number_format = "₹#,##0.00"

    # Auto-fit column widths
    for col_idx in range(1, len(headers) + 1):
        col_letter = get_column_letter(col_idx)
        max_len = max(
            len(str(ws.cell(row=r, column=col_idx).value or ""))
            for r in range(1, total_row + 1)
        )
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 36)

    wb.save(file_path)
    return file_path
