from invoicer.export import export_csv


def test_export_csv(invoice):
    assert export_csv([invoice]) == "id,customer,total\nINV-1,acme,1271.96\n"
