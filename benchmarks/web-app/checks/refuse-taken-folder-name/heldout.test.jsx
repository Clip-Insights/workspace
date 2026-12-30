import { expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Files from '@/pages/Files/Files';
import Folders from '@/pages/Folders/Folders';
import { fakeServer, file, folder, openAction, rename, show } from './library';

let server;
vi.mock('@/context/useAuth', () => {
  const authRequest = config => server.request(config);
  return { useAuth: () => ({ authRequest, isAuthenticated: true }) };
});
vi.mock('@/services/planService', () => ({ fetchMyPlan: async () => ({ plan: { max_file_size_mb: 5 } }) }));

const start = (folders, page = <Folders />, link = 'Chemistry') => {
  server = fakeServer({ folders, files: [file(10, null)] });
  return show(page, link);
};
const newFolder = async (user, name) => {
  await user.click(screen.getByRole('button', { name: 'New folder' }));
  const dialog = within(await screen.findByRole('dialog'));
  await user.type(dialog.getByLabelText('Folder name'), name);
  await user.click(dialog.getByRole('button', { name: 'Create folder' }));
  return dialog;
};

it('refuses a taken name for a new folder, then accepts a free one', async () => {
  const user = userEvent.setup();
  await start([folder(1, 'Chemistry')]);
  const dialog = await newFolder(user, '  chemistry ');
  expect((await dialog.findByRole('alert')).textContent).toContain('Chemistry');
  expect(server.state.writes).toEqual([]);
  const input = dialog.getByLabelText('Folder name');
  await user.clear(input);
  await user.type(input, 'Biology');
  await user.click(dialog.getByRole('button', { name: 'Create folder' }));
  await screen.findByRole('link', { name: 'Biology' });
  expect(server.state.writes).toHaveLength(1);
});

it('refuses a name that an older folder has with spaces around it', async () => {
  await start([folder(1, '  Chemistry ')]);
  const dialog = await newFolder(userEvent.setup(), 'Chemistry');
  expect((await dialog.findByRole('alert')).textContent).toContain('Chemistry');
  expect(server.state.writes).toEqual([]);
});

it('refuses another folder’s name in a rename', async () => {
  await start([folder(1, 'Chemistry'), folder(2, 'Physics')]);
  const dialog = await rename(userEvent.setup(), 'Physics', 'CHEMISTRY');
  expect((await dialog.findByRole('alert')).textContent).toContain('Chemistry');
  expect(server.state.writes).toEqual([]);
});

it('refuses a taken name inside Move to folder', async () => {
  const user = userEvent.setup();
  await start([folder(1, 'Chemistry')], <Files />, /^Notes 10/);
  const dialog = await openAction(user, 'Notes 10.pdf', 'Move to folder');
  await user.click(dialog.getByRole('button', { name: 'New folder' }));
  await user.type(dialog.getByLabelText('New folder name'), 'chemistry');
  await user.click(dialog.getByRole('button', { name: 'Create and move' }));
  expect((await dialog.findByRole('alert')).textContent).toContain('Chemistry');
  expect(server.state.writes).toEqual([]);
});

it('lets a folder change its own capitals', async () => {
  await start([folder(1, 'Chemistry')]);
  await rename(userEvent.setup(), 'Chemistry', 'CHEMISTRY');
  await waitFor(() => expect(server.state.writes.map(({ data }) => data)).toEqual([{ folder_id: 1, new_name: 'CHEMISTRY' }]));
  await screen.findByRole('link', { name: 'CHEMISTRY' });
});
