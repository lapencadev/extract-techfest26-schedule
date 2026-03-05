from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass, asdict
from typing import Iterable
from urllib.parse import urljoin

import requests
from lxml import html


BASE_URL = "https://t3chfest.es"
DEFAULT_PROGRAM_PATH = "/2026/programa"


@dataclass
class Talk:
	day_label: str
	start_time: str
	track: str
	title: str
	speakers: str
	event_type: str
	detail_url: str


def clean_text(value: str) -> str:
	return re.sub(r"\s+", " ", value or "").strip()


def split_track_info(track_info: str) -> tuple[str, str]:
	text = clean_text(track_info)
	if " - " not in text:
		return "", text
	start_time, track = text.split(" - ", 1)
	return clean_text(start_time), clean_text(track)


def get_event_type(class_value: str) -> str:
	classes = (class_value or "").split()
	for class_name in classes:
		if class_name.startswith("type-"):
			return class_name.replace("type-", "")
	return ""


def parse_schedule_page(program_html: str, base_url: str) -> list[Talk]:
	tree = html.fromstring(program_html)
	talks: list[Talk] = []

	day_labels = [
		clean_text(value)
		for value in tree.xpath("//fieldset[contains(@class,'day-selector')]//label/text()")
		if clean_text(value)
	]

	day_containers: Iterable[html.HtmlElement] = tree.xpath(
		"//section[contains(@class,'wrapper-big')]//div[contains(@class,'container')]"
	)

	for day_index, container in enumerate(day_containers):
		day_label = day_labels[day_index] if day_index < len(day_labels) else ""

		event_links: Iterable[html.HtmlElement] = container.xpath(
			".//div[contains(@class, 'event-wrapper')]//a[contains(@class, 'event')]"
		)

		for link in event_links:
			class_value = " ".join(link.xpath("./@class"))
			classes = set(class_value.split())

			if "blank" in classes:
				continue

			href = "".join(link.xpath("./@href"))
			detail_url = urljoin(base_url, href) if href else ""

			title = clean_text("".join(link.xpath(".//h5/text()")))
			track_info = clean_text("".join(link.xpath(".//p[contains(@class,'track-info')]/text()")))
			start_time, track = split_track_info(track_info)

			speaker_parts = link.xpath(".//div[contains(@class,'speaker-names')]//text()")
			speakers = clean_text(" ".join(clean_text(part) for part in speaker_parts if clean_text(part)))

			event_type = get_event_type(class_value)

			if not title:
				continue

			talks.append(
				Talk(
					day_label=day_label,
					start_time=start_time,
					track=track,
					title=title,
					speakers=speakers,
					event_type=event_type,
					detail_url=detail_url,
				)
			)

	return talks


def download_html(url: str, timeout: int = 20) -> str:
	headers = {
		"User-Agent": "Mozilla/5.0 (compatible; techfest-scraper/1.0)",
		"Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
	}
	response = requests.get(url, timeout=timeout, headers=headers)
	response.raise_for_status()
	return response.text


def save_csv(talks: list[Talk], output_path: str) -> None:
	fieldnames = list(asdict(talks[0]).keys()) if talks else list(Talk.__annotations__.keys())
	with open(output_path, "w", newline="", encoding="utf-8") as file:
		writer = csv.DictWriter(file, fieldnames=fieldnames)
		writer.writeheader()
		for talk in talks:
			writer.writerow(asdict(talk))


def build_program_url(base_url: str, program_path: str) -> str:
	if program_path.startswith("http://") or program_path.startswith("https://"):
		return program_path
	return urljoin(base_url, program_path)


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description="Extract TechFest 2026 schedule and export to CSV (Notion-ready)."
	)
	parser.add_argument(
		"--base-url",
		default=BASE_URL,
		help=f"Base URL of the event website (default: {BASE_URL}).",
	)
	parser.add_argument(
		"--program-path",
		default=DEFAULT_PROGRAM_PATH,
		help=f"Program page path or full URL (default: {DEFAULT_PROGRAM_PATH}).",
	)
	parser.add_argument(
		"--output",
		default="techfest_2026_schedule.csv",
		help="Output CSV filename (default: techfest_2026_schedule.csv).",
	)
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	program_url = build_program_url(args.base_url, args.program_path)
	page_html = download_html(program_url)
	talks = parse_schedule_page(page_html, args.base_url)
	save_csv(talks, args.output)

	print(f"✅ Extracted talks: {len(talks)}")
	print(f"📄 CSV saved to: {args.output}")
	print("➡️ Import this CSV in Notion using: Merge with CSV")


if __name__ == "__main__":
	main()
