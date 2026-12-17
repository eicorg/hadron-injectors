# Provenance

Snapshot made on 2026-12-17 on a BNL C-AD computer.

## Source files

- `source/parmila/pol.in` from `/cfs/ad/raparia/parmila/dbnldtl/d2012pol/dtest/`
  (dated 2012-03-09). Only the input file was copied; the ~29 MB of PARMILA
  outputs in that directory were not.

Hashes are in `SOURCE_MANIFEST.sha256`.

## Values in `madx/linac.madx`

| Quantity | Value | Reference |
|---|---|---|
| RFQ vane span | 1.6189 m | RFQs in BNL, slide 9 (https://indico.gsi.de/event/8575/contributions/37278/attachments/27044/33835/RFQs_in_BNL.pdf#page=9) |
| MEBT length | 0.7 m nominal | PAC09 MO6RFP027 (https://accelconf.web.cern.ch/PAC2009/papers/mo6rfp027.pdf) |
| DTL tank lengths and exit stations | Table 1, PARMILA column | AGS/AD/TN338 (https://technotes.bnl.gov/PDF?publicationId=30704#page=9) |

The OPPIS and upgraded LEBT are described in NAPAC25 WEP070 (figs. 1 and 3),
but no installed element stations or RFQ survey tie were found. An archived
OPPIS/LEBT AXCEL input (`/cfs/ad/raparia/axcel/boppis_lebt`) predates the
LEBT shortening and was not copied.
