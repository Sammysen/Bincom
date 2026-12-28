from django.shortcuts import render, redirect
from datetime import datetime
from django.db import transaction
from django.db.models import Max, Sum
from .models import LGA, LGAResult, Party, PollingUnit, PUResult, Ward

def lgas():
    return LGA.objects.filter(state_id=25).order_by("lga_name")

def wards():
    return list(Ward.objects.order_by("ward_name").values("uniqueid", "ward_name", "lga_id"))

def number(text):
    return int(text) if text and text.isdecimal() else None

def polling_unit(request):
    units = PollingUnit.objects.order_by("polling_unit_name")
    unit = units.filter(pk=number(request.GET.get("unit"))).first()
    rows = []
    if unit:
        rows = PUResult.objects.filter(polling_unit_uniqueid=str(unit.pk)).order_by("-party_score")
    ward_of = {(w.lga_id, w.ward_id): w.uniqueid for w in Ward.objects.all()}
    data = [{"id": u.pk, "ward": ward_of.get((u.lga_id, u.ward_id)),
             "name": f"{u.polling_unit_name or 'Unnamed'} ({u.polling_unit_number or u.pk})"}
            for u in units]
    return render(request, "pu.html", {
        "lgas": lgas(), "wards": wards(), "units": data, "unit": unit, "rows": rows,
        "total": sum(r.party_score for r in rows), "saved": "saved" in request.GET})

def lga_total(request):
    lga = lgas().filter(lga_id=number(request.GET.get("lga"))).first()
    context = {"lgas": lgas(), "lga": lga}
    if lga:
        ids = [str(pk) for pk in PollingUnit.objects.filter(lga_id=lga.lga_id).values_list("pk", flat=True)]
        results = PUResult.objects.filter(polling_unit_uniqueid__in=ids)
        summed = dict(results.values_list("party_abbreviation").annotate(Sum("party_score")))
        announced = dict(LGAResult.objects.filter(lga_name=str(lga.lga_id))
                         .values_list("party_abbreviation", "party_score"))
        rows = []
        for party in sorted(set(summed) | set(announced), key=lambda p: -summed.get(p, 0)):
            a, s = announced.get(party), summed.get(party)
            rows.append((party, s, a, None if a is None or s is None else a - s))
        context.update(rows=rows, total=sum(summed.values()),
                       counted=results.values("polling_unit_uniqueid").distinct().count(),
                       units=len(ids))
    return render(request, "lga.html", context)

def new_unit(request):
    parties = [p.partyid for p in Party.objects.order_by("id")]
    post, error = request.POST, ""
    if request.method == "POST":
        ward = Ward.objects.filter(pk=number(post.get("ward"))).first()
        name, user = post.get("name", "").strip(), post.get("user", "").strip()
        code = post.get("code", "").strip()
        scores = {p: number(post.get(p)) for p in parties}
        if not (ward and name and user and code):
            error = "Choose a ward and fill in the unit name, number and your name."
        elif any(s is None or s > 10_000_000 for s in scores.values()):
            error = "Enter a whole number for every party. Use 0 if a party got no votes."
        elif PollingUnit.objects.filter(polling_unit_number__iexact=code).exists():
            error = f"Polling unit number {code} already exists."
        else:
            stamp = {"entered_by_user": user[:50], "date_entered": datetime.now(),
                     "user_ip_address": request.META.get("REMOTE_ADDR", "")}
            with transaction.atomic():
                last = PollingUnit.objects.filter(ward_id=ward.ward_id, lga_id=ward.lga_id) \
                    .aggregate(n=Max("polling_unit_id"))["n"] or 0
                unit = PollingUnit.objects.create(
                    polling_unit_id=last + 1, ward_id=ward.ward_id, lga_id=ward.lga_id,
                    uniquewardid=ward.pk, polling_unit_name=name[:50],
                    polling_unit_number=code[:50], **stamp)
                for party, score in scores.items():
                    PUResult.objects.create(polling_unit_uniqueid=str(unit.pk),
                        party_abbreviation=party[:4], party_score=score, **stamp)
            return redirect(f"/?unit={unit.pk}&saved=1")
    return render(request, "new.html", {
        "lgas": lgas(), "wards": wards(), "post": post, "error": error,
        "parties": [(p, post.get(p, "")) for p in parties]})
