import json
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg
from django.db.models.functions import TruncMinute

from .models import Measurement


def dashboard(request):
    return render(request, "dashboard.html")


def api_latest(request):
    limit = int(request.GET.get("limit", 120))
    qs = Measurement.objects.order_by("-timestamp")[:limit]

    series = list(reversed([
        {
            "t": m.timestamp.isoformat(),
            "v": m.voltage,
            "i": m.current,
            "p": m.power,
            "d": m.duty_cycle,
        } for m in qs
    ]))

    last = series[-1] if series else None
    return JsonResponse({"last": last, "series": series})


def api_timeseries(request):
    day_str = request.GET.get("day")
    start_str = request.GET.get("start")
    end_str = request.GET.get("end")

    qs = Measurement.objects.all()

    # Filtre par jour (agrégé par minute)
    if day_str:
        day = parse_date(day_str)
        if not day:
            return JsonResponse({"error": "Invalid day format YYYY-MM-DD"}, status=400)

        start = timezone.make_aware(datetime(day.year, day.month, day.day, 0, 0, 0))
        end = start + timedelta(days=1)

        qs = qs.filter(timestamp__gte=start, timestamp__lt=end)
        qs = (
            qs.annotate(t=TruncMinute("timestamp"))
              .values("t")
              .annotate(
                  v=Avg("voltage"),
                  i=Avg("current"),
                  p=Avg("power"),
                  d=Avg("duty_cycle"),
              )
              .order_by("t")
        )

        series = [{"t": r["t"].isoformat(), "v": r["v"], "i": r["i"], "p": r["p"], "d": r["d"]} for r in qs]
        return JsonResponse({"series": series})

    # Filtre par plage horaire (points bruts)
    if start_str and end_str:
        try:
            start = datetime.fromisoformat(start_str)
            end = datetime.fromisoformat(end_str)
            if timezone.is_naive(start):
                start = timezone.make_aware(start)
            if timezone.is_naive(end):
                end = timezone.make_aware(end)
        except Exception:
            return JsonResponse({"error": "Invalid start/end ISO format"}, status=400)

        qs = qs.filter(timestamp__gte=start, timestamp__lte=end).order_by("timestamp")[:5000]
        series = [{
            "t": m.timestamp.isoformat(),
            "v": m.voltage,
            "i": m.current,
            "p": m.power,
            "d": m.duty_cycle,
        } for m in qs]
        return JsonResponse({"series": series})

    return JsonResponse({"error": "Provide day=YYYY-MM-DD OR start/end"}, status=400)


@csrf_exempt
def api_ingest(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    try:
        voltage = float(payload["voltage"])
        current = float(payload["current"])
        power = float(payload["power"])
        duty_cycle = float(payload["duty_cycle"])
        source = str(payload.get("source", ""))
    except Exception:
        return JsonResponse({"error": "Missing/invalid fields"}, status=400)

    m = Measurement.objects.create(
        timestamp=timezone.now(),
        voltage=voltage,
        current=current,
        power=power,
        duty_cycle=duty_cycle,
        source=source
    )

    return JsonResponse({"ok": True, "id": m.id})