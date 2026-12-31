import { beforeEach, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { toast } from 'sonner';
import Folders from '@/pages/Folders/Folders';
import { fakeServer, folder, rename, show } from './library';

let server;
vi.mock('@/context/useAuth', () => {
  const authRequest = config => server.request(config);
  return { useAuth: () => ({ authRequest, isAuthenticated: true }) };
});
vi.mock('sonner', () => ({ toast: Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() }) }));
const announced = () => toast.success.mock.calls.map(([message]) => String(message)).join('\n');

beforeEach(async () => {
  vi.clearAllMocks();
  server = fakeServer({ folders: [folder(1, 'Chemistry')] });
  await show(<Folders />, 'Chemistry');
});

function takeNameInAnotherTab() {
  const save = server.handlers.patch;
  server.handlers.patch = data => save({ ...data, new_name: `${data.new_name} (1)` });
}

it('lists the name the server saved', async () => {
  takeNameInAnotherTab();
  await rename(userEvent.setup(), 'Chemistry', 'Physics');
  await screen.findByRole('link', { name: 'Physics (1)' });
  expect(screen.queryByRole('link', { name: 'Physics' })).toBeNull();
});

it('confirms the name the server saved', async () => {
  takeNameInAnotherTab();
  await rename(userEvent.setup(), 'Chemistry', 'Physics');
  await waitFor(() => expect(announced()).toContain('Physics (1)'));
});

it('still shows the typed name after an ordinary rename', async () => {
  await rename(userEvent.setup(), 'Chemistry', 'Physics');
  await screen.findByRole('link', { name: 'Physics' });
  expect(announced()).toContain('Physics');
  expect(announced()).not.toContain('(1)');
  expect(server.state.writes.map(({ data }) => data)).toEqual([{ folder_id: 1, new_name: 'Physics' }]);
});
