const form = document.querySelector("#booking-form");
const modalitySelect = document.querySelector("#modality");
const daySelect = document.querySelector("#preferred_day");
const durationInput = document.querySelector("#duration_minutes");
const slotSelect = document.querySelector("#start_time");
const confirmation = document.querySelector("#confirmation");
const scheduleBody = document.querySelector("#schedule-body");
const statusTitle = document.querySelector("#status-title");

async function loadModalities() {
  const response = await fetch("/api/modalities");
  const data = await response.json();
  modalitySelect.innerHTML = data.modalities
    .map((modality) => `<option value="${modality}">${modality}</option>`)
    .join("");
  await loadSlots();
}

async function loadSlots() {
  const params = new URLSearchParams({
    modality: modalitySelect.value,
    preferred_day: daySelect.value,
    duration_minutes: durationInput.value,
  });

  const response = await fetch(`/api/slots?${params.toString()}`);
  const data = await response.json();

  if (!data.slots.length) {
    slotSelect.innerHTML = '<option value="">No slots available</option>';
    statusTitle.textContent = "No slots available";
    return;
  }

  slotSelect.innerHTML = data.slots
    .map((slot) => {
      const label = `${slot.preferred_day} ${slot.start_time}-${slot.end_time} (${slot.resource})`;
      return `<option value="${slot.start_time}">${label}</option>`;
    })
    .join("");
  statusTitle.textContent = `${data.slots.length} slots available`;
}

function renderSchedule(schedule) {
  scheduleBody.innerHTML = schedule
    .map(
      (row) => `
        <tr>
          <td>${row.preferred_day}</td>
          <td>${row.start_time}-${row.end_time}</td>
          <td>${row.patient}</td>
          <td>${row.modality}</td>
          <td>${row.resource}</td>
          <td>${row.priority}</td>
        </tr>
      `,
    )
    .join("");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = Object.fromEntries(new FormData(form).entries());
  payload.age = Number(payload.age);
  payload.duration_minutes = Number(payload.duration_minutes);

  const response = await fetch("/api/book", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const error = await response.json();
    confirmation.className = "confirmation error";
    confirmation.textContent = error.detail || "Unable to book this appointment.";
    await loadSlots();
    return;
  }

  const data = await response.json();
  const slot = data.booked_slot;
  confirmation.className = "confirmation";
  confirmation.textContent = `${data.patient.patient_name} is booked for ${slot.modality} on ${slot.preferred_day}, ${slot.start_time}-${slot.end_time} with ${slot.resource}.`;
  renderSchedule(data.schedule);
  await loadSlots();
});

[modalitySelect, daySelect, durationInput].forEach((element) => {
  element.addEventListener("change", loadSlots);
});

loadModalities();
