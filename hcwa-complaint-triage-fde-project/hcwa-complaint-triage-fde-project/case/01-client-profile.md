# 01 Client profile: Harbor City Water Authority (HCWA)
> **Fictional case.** Harbor City Water Authority, its people, systems, numbers and data are invented for this course. Do not use real customer data or real credentials anywhere in this project.

## Who HCWA is
HCWA supplies drinking water and runs the sewer network for a coastal city. It serves about 1.4 million residents through about 410,000 connections, in six districts. It employs about 2,300 people. About 60 call-centre agents, 20 dispatchers and 5 field supervisors handle complaints and repairs. A further 120 field crew staff carry out the work.

## How HCWA makes and spends money
- Income comes from water and sewer tariffs and a government subsidy. **Tariffs have been frozen until 2028**, so income is flat while costs rise.
- A large cost is water that is lost to leaks before it reaches a customer. Finance estimates each day a major leak runs costs about 18 US dollars in water.
- The regulator charges a penalty of 40 US dollars each time a serious (P1) complaint gets a crew on site later than 24 hours.

## The threat
In July 2026, hot weather and several burst mains pushed complaints to 5,600 in one month, against a normal 4,000 to 4,500. The regulator wrote to HCWA on 14 July 2026 because two water-quality reports reached Regulatory Affairs after more than six hours (the rule is two hours) and too many leak complaints waited more than 24 hours.

## The season
The board is in a service-improvement mood: it wants residents to see faster repairs. At the same time the Chief Executive is measured on regulator findings, so control matters as much as speed. Both goals are alive. They pull in opposite directions: faster dispatch means fewer human checks, while the regulator wants every priority decision to be explainable and recorded.

## The sector rules
1. Serious complaints have fixed clocks (see case/04).
2. Every priority decision must be explainable and kept for five years.
3. Customer personal data cannot leave the country, by regulation, by HCWA's customer terms and by HCWA's own policy.
4. A person, not software, makes the final dispatch call on serious complaints.

## Where complaints come from
| Channel | Share |
|---|---|
| Phone call centre | 46% |
| WhatsApp | 24% |
| Web form | 14% |
| Email | 10% |
| Walk-in at a district office | 6% |

About 4,500 complaints arrive each month (data/volume_by_month.csv). About one complaint in four comes in Arabic.

## How a complaint is handled today
1. A resident contacts HCWA by one of the five channels.
2. A call-centre agent logs it in ServiceDesk Cloud and chooses one of **40 categories** by hand. The agent looks up the address in AquaBill.
3. A dispatcher in the district reads the queue, decides the urgency, and **creates a work order in FieldFlow by hand** (about 6 minutes per complaint).
4. A field supervisor assigns a crew. The crew visits and updates FieldFlow.
5. The complaint is closed and the resident receives an SMS.
6. For water-quality complaints the agent phones Regulatory Affairs by hand.

About one in four complaints is sent to the wrong team first and has to be rerouted. Nobody currently sees where an individual complaint is waiting.

## Your engagement
You are a Forward Deployed Engineer (FDE) from a partner firm, part of a team of three. HCWA has asked for a **Complaint Triage and Dispatch Preparation service**. For each incoming complaint it should:
- read the message, in English or Arabic, and suggest a category and an urgency;
- find the location and the customer (read only, from AquaBill);
- hide personal details before any analysis;
- prepare a draft work order in FieldFlow;
- alert Regulatory Affairs at once when water quality is involved;
- show the dispatcher the reason for its suggestion.

A person always makes the final decision. This is decision support, not an autopilot. A pilot in Districts 3 and 4 is planned for Monday 12 April 2027.
