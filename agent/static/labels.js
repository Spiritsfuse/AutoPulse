/* Shared plain-language labels (English / Hindi / Hinglish) and ready-reply templates. */
(function () {
  AP.addDict({
    en: {
      i_service_booking: 'Service booking', i_reschedule: 'Change appointment', i_cancel: 'Cancel booking', i_pickup_drop: 'Car pickup & drop',
      i_complaint: 'Complaint', i_insurance_renewal: 'Insurance renewal', i_payment_query: 'Bill / payment question', i_status_query: 'Car status check', i_other: 'General question',
      s_periodic_service: 'Regular service', s_brakes: 'Brakes', s_ac: 'AC cooling', s_engine: 'Engine', s_electrical: 'Electrical', s_battery: 'Battery',
      s_tyres: 'Tyres / alignment', s_body_paint: 'Dent / paint', s_noise_vibration: 'Noise / vibration', s_other: 'Other car issue', s_none: '',
      b_booked: 'Slot booked', b_awaiting_customer: 'Asking customer for a time', b_not_needed: 'No booking needed',
      m_positive: 'Happy', m_neutral: 'Calm', m_frustrated: 'Annoyed', m_angry: 'Angry',
      u_high: 'High', u_medium: 'Medium', u_low: 'Low',
      w_morning: 'Morning', w_afternoon: 'Afternoon', w_evening: 'Evening',
      l_new_car: 'Buying a new car', l_exchange: 'Exchanging old car', l_accessories: 'Accessories', l_extended_warranty: 'Extended warranty', l_none: 'Sales enquiry',
      r_call_now: 'Namaste {n}, this is {dealer}. I am very sorry about the trouble with your {car}. I will call you in 2 minutes to sort this out.',
      r_ask_time: 'Namaste {n}, which time suits you for your {car} service: morning, afternoon or evening?',
      r_booked: 'Namaste {n}, your {car} service is confirmed for {date} ({win}). See you at {dealer}.',
      r_update: 'Namaste {n}, our team is working on your {car}. We will update you shortly.',
    },
    hi: {
      i_service_booking: 'सर्विस बुकिंग', i_reschedule: 'अपॉइंटमेंट बदलना', i_cancel: 'बुकिंग रद्द करना', i_pickup_drop: 'गाड़ी पिकअप और ड्रॉप',
      i_complaint: 'शिकायत', i_insurance_renewal: 'बीमा रिन्यूअल', i_payment_query: 'बिल / भुगतान का सवाल', i_status_query: 'गाड़ी की स्थिति', i_other: 'सामान्य सवाल',
      s_periodic_service: 'नियमित सर्विस', s_brakes: 'ब्रेक', s_ac: 'एसी की कूलिंग', s_engine: 'इंजन', s_electrical: 'इलेक्ट्रिकल', s_battery: 'बैटरी',
      s_tyres: 'टायर / अलाइनमेंट', s_body_paint: 'डेंट / पेंट', s_noise_vibration: 'आवाज़ / कंपन', s_other: 'अन्य समस्या', s_none: '',
      b_booked: 'स्लॉट बुक हो गया', b_awaiting_customer: 'ग्राहक से समय पूछना है', b_not_needed: 'बुकिंग की ज़रूरत नहीं',
      m_positive: 'खुश', m_neutral: 'शांत', m_frustrated: 'नाराज़', m_angry: 'गुस्से में',
      u_high: 'ज़्यादा', u_medium: 'मध्यम', u_low: 'कम',
      w_morning: 'सुबह', w_afternoon: 'दोपहर', w_evening: 'शाम',
      l_new_car: 'नई कार लेना', l_exchange: 'पुरानी कार बदलना', l_accessories: 'एक्सेसरीज़', l_extended_warranty: 'एक्सटेंडेड वारंटी', l_none: 'सेल्स पूछताछ',
      r_call_now: 'नमस्ते {n}, मैं {dealer} से बोल रहा हूँ। आपकी {car} में हुई परेशानी के लिए माफ़ी चाहता हूँ। मैं 2 मिनट में आपको कॉल करके इसे ठीक करता हूँ।',
      r_ask_time: 'नमस्ते {n}, आपकी {car} की सर्विस के लिए कौन सा समय ठीक रहेगा: सुबह, दोपहर या शाम?',
      r_booked: 'नमस्ते {n}, आपकी {car} की सर्विस {date} ({win}) के लिए पक्की हो गई है। {dealer} में मिलते हैं।',
      r_update: 'नमस्ते {n}, हमारी टीम आपकी {car} पर काम कर रही है। जल्द ही आपको अपडेट देंगे।',
    },
    hing: {
      i_service_booking: 'Service booking', i_reschedule: 'Appointment badalna', i_cancel: 'Booking cancel karna', i_pickup_drop: 'Car pickup aur drop',
      i_complaint: 'Shikayat', i_insurance_renewal: 'Insurance renewal', i_payment_query: 'Bill / payment ka sawal', i_status_query: 'Car ka status', i_other: 'Aam sawal',
      s_periodic_service: 'Regular service', s_brakes: 'Brakes', s_ac: 'AC cooling', s_engine: 'Engine', s_electrical: 'Electrical', s_battery: 'Battery',
      s_tyres: 'Tyres / alignment', s_body_paint: 'Dent / paint', s_noise_vibration: 'Awaaz / vibration', s_other: 'Doosri problem', s_none: '',
      b_booked: 'Slot book ho gaya', b_awaiting_customer: 'Customer se time poochna hai', b_not_needed: 'Booking ki zaroorat nahi',
      m_positive: 'Khush', m_neutral: 'Shaant', m_frustrated: 'Naraz', m_angry: 'Gusse mein',
      u_high: 'Zyada', u_medium: 'Medium', u_low: 'Kam',
      w_morning: 'Subah', w_afternoon: 'Dopahar', w_evening: 'Shaam',
      l_new_car: 'Nayi car lena', l_exchange: 'Purani car exchange', l_accessories: 'Accessories', l_extended_warranty: 'Extended warranty', l_none: 'Sales enquiry',
      r_call_now: 'Namaste {n}, main {dealer} se bol raha hoon. Aapki {car} ki pareshani ke liye maafi chahta hoon. Main 2 minute mein aapko call karke isse theek karta hoon.',
      r_ask_time: 'Namaste {n}, aapki {car} ki service ke liye kaunsa time theek rahega: subah, dopahar ya shaam?',
      r_booked: 'Namaste {n}, aapki {car} ki service {date} ({win}) ke liye confirm ho gayi hai. {dealer} mein milte hain.',
      r_update: 'Namaste {n}, hamari team aapki {car} par kaam kar rahi hai. Jaldi update denge.',
    },
  });

  AP.label = (prefix, key) => (key ? AP.t(prefix + '_' + key) : '');

  AP.fmtDate = function (iso, withDay) {
    if (!iso) return '';
    const d = new Date(iso.length === 10 ? iso + 'T00:00:00+05:30' : iso);
    if (isNaN(d.getTime())) return iso;
    const o = { day: 'numeric', month: 'short', timeZone: 'Asia/Kolkata' };
    if (withDay) o.weekday = 'short';
    return d.toLocaleDateString(AP.locale(), o);
  };
  AP.fmtDateTime = function (iso) {
    if (!iso) return '';
    const d = new Date(iso);
    if (isNaN(d.getTime())) return '';
    return d.toLocaleDateString(AP.locale(), { day: 'numeric', month: 'short', timeZone: 'Asia/Kolkata' }) + ', ' +
      d.toLocaleTimeString(AP.locale(), { hour: 'numeric', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata' });
  };

  // Which ready reply fits this case, written in the chosen language.
  AP.replyKind = function (t) {
    if (t.escalation && t.escalation.escalate) return 'call_now';
    if (t.booking && t.booking.status === 'awaiting_customer') return 'ask_time';
    if (t.booking && t.booking.status === 'booked' && t.requested_slot) return 'booked';
    return 'update';
  };
  AP.replyText = function (lang, kind, v) {
    const saved = AP.lang;
    AP.lang = lang;
    const out = AP.t('r_' + kind, v);
    AP.lang = saved;
    return out;
  };
  AP.replyVars = function (lang, it, slot) {
    const saved = AP.lang; AP.lang = lang;
    const first = it.meta && it.meta.customer_name ? it.meta.customer_name.split(' ')[0] + ' ji' : 'ji';
    const s = slot || (it.ticket && it.ticket.requested_slot);
    const v = {
      n: first,
      car: (it.ticket.vehicle && it.ticket.vehicle.model) || 'car',
      dealer: (it.thread && it.thread.dealership) ? it.thread.dealership.split(',')[0] : 'our service centre',
      date: s ? AP.fmtDate(s.date, true) : '',
      win: s ? AP.t('w_' + s.window) : '',
    };
    AP.lang = saved;
    return v;
  };
})();
