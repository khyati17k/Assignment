import { useDispatch, useSelector } from "react-redux";
import { setSelectedHcp } from "../features/interactions/interactionsSlice.js";

export default function HcpSelector() {
  const dispatch = useDispatch();
  const { hcps, selectedHcpId } = useSelector((state) => state.interactions);
  const hcp = hcps.find((item) => String(item.id) === String(selectedHcpId));

  return (
    <section className="panel hcp-panel">
      <label htmlFor="hcp">Healthcare Professional</label>
      <select id="hcp" value={selectedHcpId} onChange={(event) => dispatch(setSelectedHcp(Number(event.target.value)))}>
        {hcps.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
      </select>
      {hcp && (
        <div className="hcp-details">
          <strong>{hcp.specialty}</strong>
          <span>{hcp.institution}</span>
          <span>{hcp.territory} | {hcp.segment}</span>
        </div>
      )}
    </section>
  );
}
